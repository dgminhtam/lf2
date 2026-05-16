param(
  [Parameter(Mandatory = $true)]
  [string] $InputPath,

  [Parameter(Mandatory = $true)]
  [string] $OutputPath,

  [double] $Strength = 0.35
)

$ErrorActionPreference = "Stop"

Add-Type -AssemblyName System.Drawing

if (-not ("Lf2AlphaEdgeCleanerV1" -as [type])) {
  Add-Type -ReferencedAssemblies "System.Drawing" -TypeDefinition @'
using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.IO;
using System.Runtime.InteropServices;

public sealed class Lf2AlphaEdgeCleanResult
{
    public string OutputPath;
    public int Width;
    public int Height;
    public double Strength;
    public int EdgePixelsAdjusted;
}

public static class Lf2AlphaEdgeCleanerV1
{
    public static Lf2AlphaEdgeCleanResult Process(string inputPath, string outputPath, double strength)
    {
        using (Bitmap loaded = (Bitmap)Image.FromFile(inputPath))
        using (Bitmap source = new Bitmap(loaded.Width, loaded.Height, PixelFormat.Format32bppArgb))
        {
            using (Graphics graphics = Graphics.FromImage(source))
            {
                graphics.CompositingMode = CompositingMode.SourceCopy;
                graphics.DrawImage(loaded, 0, 0, loaded.Width, loaded.Height);
            }

            int width = source.Width;
            int height = source.Height;
            Rectangle rect = new Rectangle(0, 0, width, height);
            byte[] pixels = ReadPixels(source, rect);
            byte[] outputPixels = new byte[pixels.Length];
            int changed = 0;

            for (int y = 0; y < height; y++)
            {
                for (int x = 0; x < width; x++)
                {
                    int offset = (y * width + x) * 4;
                    byte a = pixels[offset + 3];
                    if (a == 0)
                    {
                        outputPixels[offset] = 0;
                        outputPixels[offset + 1] = 0;
                        outputPixels[offset + 2] = 0;
                        outputPixels[offset + 3] = 0;
                        continue;
                    }

                    bool touchesTransparent = false;
                    int sumR = 0;
                    int sumG = 0;
                    int sumB = 0;
                    int count = 0;

                    for (int ny = y - 1; ny <= y + 1; ny++)
                    {
                        for (int nx = x - 1; nx <= x + 1; nx++)
                        {
                            if (nx < 0 || ny < 0 || nx >= width || ny >= height || (nx == x && ny == y)) continue;
                            int nOffset = (ny * width + nx) * 4;
                            if (pixels[nOffset + 3] == 0)
                            {
                                touchesTransparent = true;
                            }
                            else
                            {
                                sumB += pixels[nOffset];
                                sumG += pixels[nOffset + 1];
                                sumR += pixels[nOffset + 2];
                                count++;
                            }
                        }
                    }

                    byte b = pixels[offset];
                    byte g = pixels[offset + 1];
                    byte r = pixels[offset + 2];
                    byte newB = b;
                    byte newG = g;
                    byte newR = r;

                    if (touchesTransparent && count > 0)
                    {
                        double avgB = (double)sumB / count;
                        double avgG = (double)sumG / count;
                        double avgR = (double)sumR / count;
                        if (avgB > b) newB = ClampByte(b + ((avgB - b) * strength));
                        if (avgG > g) newG = ClampByte(g + ((avgG - g) * strength));
                        if (avgR > r) newR = ClampByte(r + ((avgR - r) * strength));
                        if (newB != b || newG != g || newR != r) changed++;
                    }

                    outputPixels[offset] = newB;
                    outputPixels[offset + 1] = newG;
                    outputPixels[offset + 2] = newR;
                    outputPixels[offset + 3] = a;
                }
            }

            SavePixels(outputPath, width, height, rect, outputPixels);
            return new Lf2AlphaEdgeCleanResult {
                OutputPath = outputPath,
                Width = width,
                Height = height,
                Strength = strength,
                EdgePixelsAdjusted = changed
            };
        }
    }

    private static byte[] ReadPixels(Bitmap bitmap, Rectangle rect)
    {
        BitmapData data = bitmap.LockBits(rect, ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb);
        byte[] pixels = new byte[Math.Abs(data.Stride) * bitmap.Height];
        Marshal.Copy(data.Scan0, pixels, 0, pixels.Length);
        bitmap.UnlockBits(data);
        return pixels;
    }

    private static void SavePixels(string outputPath, int width, int height, Rectangle rect, byte[] pixels)
    {
        string directory = Path.GetDirectoryName(outputPath);
        if (!String.IsNullOrEmpty(directory)) Directory.CreateDirectory(directory);

        using (Bitmap output = new Bitmap(width, height, PixelFormat.Format32bppArgb))
        {
            BitmapData data = output.LockBits(rect, ImageLockMode.WriteOnly, PixelFormat.Format32bppArgb);
            Marshal.Copy(pixels, 0, data.Scan0, pixels.Length);
            output.UnlockBits(data);
            output.Save(outputPath, GetImageFormat(outputPath));
        }
    }

    private static byte ClampByte(double value)
    {
        return (byte)Math.Max(0, Math.Min(255, (int)Math.Round(value)));
    }

    private static ImageFormat GetImageFormat(string path)
    {
        string ext = Path.GetExtension(path).ToLowerInvariant();
        return ext == ".bmp" ? ImageFormat.Bmp : ImageFormat.Png;
    }
}
'@
}

$result = [Lf2AlphaEdgeCleanerV1]::Process(
  (Resolve-Path -LiteralPath $InputPath).Path,
  $OutputPath,
  $Strength
)
$result | ConvertTo-Json
