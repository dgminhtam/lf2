param(
  [Parameter(Mandatory = $true)]
  [string] $InputPath,

  [Parameter(Mandatory = $true)]
  [string] $OutputPath,

  [double] $Sharpen = 0.25,
  [double] $Contrast = 1.04,
  [double] $Saturation = 1.03,
  [switch] $MicroResample
)

$ErrorActionPreference = "Stop"

Add-Type -AssemblyName System.Drawing

if (-not ("Lf2ArgbEnhancerV1" -as [type])) {
  Add-Type -ReferencedAssemblies "System.Drawing" -TypeDefinition @'
using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.IO;
using System.Runtime.InteropServices;

public sealed class Lf2ArgbEnhanceResult
{
    public string OutputPath;
    public int Width;
    public int Height;
    public double Sharpen;
    public double Contrast;
    public double Saturation;
    public bool MicroResample;
    public int VisiblePixelsAdjusted;
}

public static class Lf2ArgbEnhancerV1
{
    public static Lf2ArgbEnhanceResult Process(string inputPath, string outputPath, double sharpen, double contrast, double saturation, bool microResample)
    {
        using (Bitmap loaded = (Bitmap)Image.FromFile(inputPath))
        using (Bitmap source = PrepareSource(loaded, microResample))
        {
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

                    int sumR = 0;
                    int sumG = 0;
                    int sumB = 0;
                    int count = 0;
                    for (int ny = Math.Max(0, y - 1); ny <= Math.Min(height - 1, y + 1); ny++)
                    {
                        for (int nx = Math.Max(0, x - 1); nx <= Math.Min(width - 1, x + 1); nx++)
                        {
                            int nOffset = (ny * width + nx) * 4;
                            if (pixels[nOffset + 3] > 0)
                            {
                                sumB += pixels[nOffset];
                                sumG += pixels[nOffset + 1];
                                sumR += pixels[nOffset + 2];
                                count++;
                            }
                        }
                    }

                    double b = pixels[offset];
                    double g = pixels[offset + 1];
                    double r = pixels[offset + 2];
                    double blurB = count > 0 ? (double)sumB / count : b;
                    double blurG = count > 0 ? (double)sumG / count : g;
                    double blurR = count > 0 ? (double)sumR / count : r;

                    b = b + ((b - blurB) * sharpen);
                    g = g + ((g - blurG) * sharpen);
                    r = r + ((r - blurR) * sharpen);

                    b = ((b - 128) * contrast) + 128;
                    g = ((g - 128) * contrast) + 128;
                    r = ((r - 128) * contrast) + 128;

                    double gray = (r * 0.299) + (g * 0.587) + (b * 0.114);
                    r = gray + ((r - gray) * saturation);
                    g = gray + ((g - gray) * saturation);
                    b = gray + ((b - gray) * saturation);

                    byte newB = ClampByte(b);
                    byte newG = ClampByte(g);
                    byte newR = ClampByte(r);
                    if (newB != pixels[offset] || newG != pixels[offset + 1] || newR != pixels[offset + 2]) changed++;

                    outputPixels[offset] = newB;
                    outputPixels[offset + 1] = newG;
                    outputPixels[offset + 2] = newR;
                    outputPixels[offset + 3] = a;
                }
            }

            SavePixels(outputPath, width, height, rect, outputPixels);
            return new Lf2ArgbEnhanceResult {
                OutputPath = outputPath,
                Width = width,
                Height = height,
                Sharpen = sharpen,
                Contrast = contrast,
                Saturation = saturation,
                MicroResample = microResample,
                VisiblePixelsAdjusted = changed
            };
        }
    }

    private static Bitmap PrepareSource(Bitmap loaded, bool microResample)
    {
        if (!microResample)
        {
            Bitmap copy = new Bitmap(loaded.Width, loaded.Height, PixelFormat.Format32bppArgb);
            using (Graphics graphics = Graphics.FromImage(copy))
            {
                graphics.CompositingMode = CompositingMode.SourceCopy;
                graphics.DrawImage(loaded, 0, 0, loaded.Width, loaded.Height);
            }
            return copy;
        }

        using (Bitmap up = new Bitmap(loaded.Width * 2, loaded.Height * 2, PixelFormat.Format32bppArgb))
        {
            using (Graphics graphics = Graphics.FromImage(up))
            {
                graphics.CompositingMode = CompositingMode.SourceCopy;
                graphics.InterpolationMode = InterpolationMode.HighQualityBicubic;
                graphics.DrawImage(loaded, 0, 0, up.Width, up.Height);
            }

            Bitmap down = new Bitmap(loaded.Width, loaded.Height, PixelFormat.Format32bppArgb);
            using (Graphics graphics = Graphics.FromImage(down))
            {
                graphics.CompositingMode = CompositingMode.SourceCopy;
                graphics.InterpolationMode = InterpolationMode.HighQualityBicubic;
                graphics.DrawImage(up, 0, 0, down.Width, down.Height);
            }
            return down;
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

$result = [Lf2ArgbEnhancerV1]::Process(
  (Resolve-Path -LiteralPath $InputPath).Path,
  $OutputPath,
  $Sharpen,
  $Contrast,
  $Saturation,
  [bool]$MicroResample
)
$result | ConvertTo-Json
