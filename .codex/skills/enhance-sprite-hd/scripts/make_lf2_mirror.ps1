param(
  [Parameter(Mandatory = $true)]
  [string] $InputPath,

  [string] $OutputPath,

  [ValidateSet("Auto", "Argb", "PureBlack")]
  [string] $Mode = "PureBlack"
)

$ErrorActionPreference = "Stop"

Add-Type -AssemblyName System.Drawing

function Get-BmpBitsPerPixel {
  param([string] $Path)

  $bytes = [System.IO.File]::ReadAllBytes((Resolve-Path -LiteralPath $Path))
  if ($bytes.Length -lt 54 -or [Text.Encoding]::ASCII.GetString($bytes, 0, 2) -ne "BM") {
    return $null
  }

  return [BitConverter]::ToUInt16($bytes, 28)
}

function Test-BitmapHasTransparentAlpha {
  param([System.Drawing.Bitmap] $Bitmap)

  for ($y = 0; $y -lt $Bitmap.Height; $y++) {
    for ($x = 0; $x -lt $Bitmap.Width; $x++) {
      if ($Bitmap.GetPixel($x, $y).A -lt 255) {
        return $true
      }
    }
  }

  return $false
}

function Save-ArgbBmp32 {
  param(
    [System.Drawing.Bitmap] $Bitmap,
    [string] $Path
  )

  $width = $Bitmap.Width
  $height = $Bitmap.Height
  $rect = New-Object System.Drawing.Rectangle 0, 0, $width, $height
  $data = $Bitmap.LockBits($rect, [System.Drawing.Imaging.ImageLockMode]::ReadOnly, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
  try {
    $stride = [Math]::Abs($data.Stride)
    $pixels = New-Object byte[] ($stride * $height)
    [System.Runtime.InteropServices.Marshal]::Copy($data.Scan0, $pixels, 0, $pixels.Length)
  }
  finally {
    $Bitmap.UnlockBits($data)
  }

  $rowSize = $width * 4
  $imageSize = $rowSize * $height
  $headerSize = 108
  $pixelOffset = 14 + $headerSize
  $fileSize = $pixelOffset + $imageSize

  $stream = [System.IO.File]::Create($Path)
  $writer = New-Object System.IO.BinaryWriter $stream
  try {
    $writer.Write([byte][char]'B')
    $writer.Write([byte][char]'M')
    $writer.Write([uint32]$fileSize)
    $writer.Write([uint16]0)
    $writer.Write([uint16]0)
    $writer.Write([uint32]$pixelOffset)

    $writer.Write([uint32]$headerSize)
    $writer.Write([int32]$width)
    $writer.Write([int32](-$height))
    $writer.Write([uint16]1)
    $writer.Write([uint16]32)
    $writer.Write([uint32]3)
    $writer.Write([uint32]$imageSize)
    $writer.Write([int32]2835)
    $writer.Write([int32]2835)
    $writer.Write([uint32]0)
    $writer.Write([uint32]0)
    $writer.Write([uint32]0x00FF0000)
    $writer.Write([uint32]0x0000FF00)
    $writer.Write([uint32]0x000000FF)
    $writer.Write([uint32]4278190080)
    $writer.Write([uint32]0x73524742)
    for ($i = 0; $i -lt 12; $i++) {
      $writer.Write([uint32]0)
    }

    for ($y = 0; $y -lt $height; $y++) {
      $writer.Write($pixels, $y * $stride, $rowSize)
    }
  }
  finally {
    $writer.Dispose()
    $stream.Dispose()
  }
}

if (-not $OutputPath) {
  $directory = Split-Path -Parent $InputPath
  $name = [System.IO.Path]::GetFileNameWithoutExtension($InputPath)
  $extension = [System.IO.Path]::GetExtension($InputPath)
  $OutputPath = Join-Path $directory "$($name)_mirror$extension"
}

$resolvedInput = Resolve-Path -LiteralPath $InputPath
$source = [System.Drawing.Bitmap]::FromFile($resolvedInput)
try {
  $effectiveMode = $Mode
  if ($effectiveMode -eq "Auto") {
    $sourceBits = Get-BmpBitsPerPixel -Path $resolvedInput
    if ($sourceBits -eq 32 -or (Test-BitmapHasTransparentAlpha -Bitmap $source)) {
      $effectiveMode = "Argb"
    }
    else {
      $effectiveMode = "PureBlack"
    }
  }

  $pixelFormat = if ($effectiveMode -eq "Argb") {
    [System.Drawing.Imaging.PixelFormat]::Format32bppArgb
  }
  else {
    [System.Drawing.Imaging.PixelFormat]::Format24bppRgb
  }

  $output = New-Object System.Drawing.Bitmap $source.Width, $source.Height, $pixelFormat
  $graphics = [System.Drawing.Graphics]::FromImage($output)
  try {
    if ($effectiveMode -eq "Argb") {
      $graphics.Clear([System.Drawing.Color]::Transparent)
      $graphics.CompositingMode = [System.Drawing.Drawing2D.CompositingMode]::SourceCopy
    }
    else {
      $graphics.Clear([System.Drawing.Color]::Black)
      $graphics.CompositingMode = [System.Drawing.Drawing2D.CompositingMode]::SourceOver
    }

    $graphics.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::NearestNeighbor
    $graphics.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::None
    $graphics.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::Half
    $graphics.TranslateTransform($source.Width, 0)
    $graphics.ScaleTransform(-1, 1)
    $graphics.DrawImage($source, 0, 0, $source.Width, $source.Height)

    $directory = Split-Path -Parent $OutputPath
    if ($directory -and -not (Test-Path -LiteralPath $directory)) {
      New-Item -ItemType Directory -Path $directory | Out-Null
    }

    if ($effectiveMode -eq "Argb") {
      Save-ArgbBmp32 -Bitmap $output -Path $OutputPath
    }
    else {
      $output.Save($OutputPath, [System.Drawing.Imaging.ImageFormat]::Bmp)
    }
    $formatLabel = if ($effectiveMode -eq "Argb") { "32bpp ARGB BMP experiment" } else { "24bpp RGB BMP, pure-black runtime" }
    Write-Output "Saved $OutputPath ($($source.Width) x $($source.Height), $formatLabel)"
  }
  finally {
    $graphics.Dispose()
    $output.Dispose()
  }
}
finally {
  $source.Dispose()
}
