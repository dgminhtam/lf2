param(
  [Parameter(Mandatory = $true)]
  [string] $InputPath,

  [Parameter(Mandatory = $true)]
  [string] $OutputPath,

  [int] $TargetWidth = 0,
  [int] $TargetHeight = 0,

  [ValidateSet("Argb", "PureBlack")]
  [string] $Mode = "PureBlack"
)

$ErrorActionPreference = "Stop"

Add-Type -AssemblyName System.Drawing

function New-Lf2RuntimeBitmap {
  param(
    [int] $Width,
    [int] $Height,
    [string] $Mode
  )

  if ($Mode -eq "PureBlack") {
    return New-Object System.Drawing.Bitmap $Width, $Height, ([System.Drawing.Imaging.PixelFormat]::Format24bppRgb)
  }

  return New-Object System.Drawing.Bitmap $Width, $Height, ([System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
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

$source = [System.Drawing.Bitmap]::FromFile((Resolve-Path -LiteralPath $InputPath))
try {
  $width = if ($TargetWidth -gt 0) { $TargetWidth } else { $source.Width }
  $height = if ($TargetHeight -gt 0) { $TargetHeight } else { $source.Height }

  $output = New-Lf2RuntimeBitmap -Width $width -Height $height -Mode $Mode
  $graphics = [System.Drawing.Graphics]::FromImage($output)
  try {
    if ($Mode -eq "PureBlack") {
      $graphics.Clear([System.Drawing.Color]::Black)
      $graphics.CompositingMode = [System.Drawing.Drawing2D.CompositingMode]::SourceOver
    }
    else {
      $graphics.Clear([System.Drawing.Color]::Transparent)
      $graphics.CompositingMode = [System.Drawing.Drawing2D.CompositingMode]::SourceCopy
    }

    if ($width -eq $source.Width -and $height -eq $source.Height) {
      $graphics.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::NearestNeighbor
      $graphics.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::None
      $graphics.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::Half
    }
    else {
      $graphics.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
      $graphics.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::HighQuality
      $graphics.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality
    }

    $graphics.DrawImage($source, 0, 0, $width, $height)

    $directory = Split-Path -Parent $OutputPath
    if ($directory -and -not (Test-Path -LiteralPath $directory)) {
      New-Item -ItemType Directory -Path $directory | Out-Null
    }

    if ($Mode -eq "PureBlack") {
      $output.Save($OutputPath, [System.Drawing.Imaging.ImageFormat]::Bmp)
    }
    else {
      Save-ArgbBmp32 -Bitmap $output -Path $OutputPath
    }
    $formatLabel = if ($Mode -eq "PureBlack") { "24bpp RGB BMP, pure-black runtime" } else { "32bpp ARGB BMP experiment" }
    Write-Output "Saved $OutputPath ($width x $height, $formatLabel)"
  }
  finally {
    $graphics.Dispose()
    $output.Dispose()
  }
}
finally {
  $source.Dispose()
}
