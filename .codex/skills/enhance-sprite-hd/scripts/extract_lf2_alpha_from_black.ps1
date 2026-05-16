param(
  [Parameter(Mandatory = $true)]
  [string] $InputPath,

  [Parameter(Mandatory = $true)]
  [string] $OutputPath,

  [int] $Threshold = 8
)

$ErrorActionPreference = "Stop"

Add-Type -AssemblyName System.Drawing

if (-not ("Lf2AlphaExtractorV1" -as [type])) {
  Add-Type -ReferencedAssemblies "System.Drawing" -TypeDefinition @'
using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.IO;
using System.Runtime.InteropServices;

public sealed class Lf2AlphaExtractResult
{
    public string OutputPath;
    public int Width;
    public int Height;
    public int Threshold;
    public int TransparentPixels;
    public int VisiblePixels;
}

public static class Lf2AlphaExtractorV1
{
    public static Lf2AlphaExtractResult Process(string inputPath, string outputPath, int threshold)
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
            BitmapData srcData = source.LockBits(rect, ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb);
            byte[] pixels = new byte[Math.Abs(srcData.Stride) * height];
            Marshal.Copy(srcData.Scan0, pixels, 0, pixels.Length);
            source.UnlockBits(srcData);

            bool[] background = new bool[width * height];
            int[] queue = new int[width * height];
            int head = 0;
            int tail = 0;

            Action<int, int> addIfBackground = (x, y) =>
            {
                if (x < 0 || y < 0 || x >= width || y >= height) return;
                int index = y * width + x;
                if (background[index]) return;

                int offset = (y * width + x) * 4;
                byte b = pixels[offset];
                byte g = pixels[offset + 1];
                byte r = pixels[offset + 2];
                byte a = pixels[offset + 3];
                if (a == 0 || (r <= threshold && g <= threshold && b <= threshold))
                {
                    background[index] = true;
                    queue[tail++] = index;
                }
            };

            for (int x = 0; x < width; x++)
            {
                addIfBackground(x, 0);
                addIfBackground(x, height - 1);
            }
            for (int y = 0; y < height; y++)
            {
                addIfBackground(0, y);
                addIfBackground(width - 1, y);
            }

            while (head < tail)
            {
                int encoded = queue[head++];
                int x = encoded % width;
                int y = encoded / width;
                addIfBackground(x - 1, y);
                addIfBackground(x + 1, y);
                addIfBackground(x, y - 1);
                addIfBackground(x, y + 1);
            }

            int transparent = 0;
            int visible = 0;
            byte[] outputPixels = new byte[pixels.Length];
            for (int y = 0; y < height; y++)
            {
                for (int x = 0; x < width; x++)
                {
                    int index = y * width + x;
                    int offset = index * 4;
                    if (background[index])
                    {
                        outputPixels[offset] = 0;
                        outputPixels[offset + 1] = 0;
                        outputPixels[offset + 2] = 0;
                        outputPixels[offset + 3] = 0;
                        transparent++;
                    }
                    else
                    {
                        outputPixels[offset] = pixels[offset];
                        outputPixels[offset + 1] = pixels[offset + 1];
                        outputPixels[offset + 2] = pixels[offset + 2];
                        outputPixels[offset + 3] = pixels[offset + 3] == 0 ? (byte)255 : pixels[offset + 3];
                        visible++;
                    }
                }
            }

            string directory = Path.GetDirectoryName(outputPath);
            if (!String.IsNullOrEmpty(directory)) Directory.CreateDirectory(directory);

            using (Bitmap output = new Bitmap(width, height, PixelFormat.Format32bppArgb))
            {
                BitmapData outData = output.LockBits(rect, ImageLockMode.WriteOnly, PixelFormat.Format32bppArgb);
                Marshal.Copy(outputPixels, 0, outData.Scan0, outputPixels.Length);
                output.UnlockBits(outData);
                output.Save(outputPath, GetImageFormat(outputPath));
            }

            return new Lf2AlphaExtractResult {
                OutputPath = outputPath,
                Width = width,
                Height = height,
                Threshold = threshold,
                TransparentPixels = transparent,
                VisiblePixels = visible
            };
        }
    }

    private static ImageFormat GetImageFormat(string path)
    {
        string ext = Path.GetExtension(path).ToLowerInvariant();
        return ext == ".bmp" ? ImageFormat.Bmp : ImageFormat.Png;
    }
}
'@
}

$result = [Lf2AlphaExtractorV1]::Process(
  (Resolve-Path -LiteralPath $InputPath).Path,
  $OutputPath,
  $Threshold
)
$result | ConvertTo-Json
