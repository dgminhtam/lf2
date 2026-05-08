param(
  [Parameter(Mandatory = $true)]
  [string] $InputPath,

  [Parameter(Mandatory = $true)]
  [string] $OutputPath,

  [int] $Scale = 2,
  [string] $Background = "Black"
)

Add-Type -AssemblyName System.Drawing

$source = [System.Drawing.Bitmap]::FromFile($InputPath)
try {
  $outputWidth = $source.Width * $Scale
  $outputHeight = $source.Height * $Scale

  $output = New-Object System.Drawing.Bitmap $outputWidth, $outputHeight, ([System.Drawing.Imaging.PixelFormat]::Format24bppRgb)
  $graphics = $null
  try {
    $graphics = [System.Drawing.Graphics]::FromImage($output)
    $graphics.Clear([System.Drawing.Color]::FromName($Background))
    $graphics.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::NearestNeighbor
    $graphics.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::None
    $graphics.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::Half

    $sourceRect = New-Object System.Drawing.Rectangle 0, 0, $source.Width, $source.Height
    $destRect = New-Object System.Drawing.Rectangle 0, 0, $outputWidth, $outputHeight
    $graphics.DrawImage($source, $destRect, $sourceRect, [System.Drawing.GraphicsUnit]::Pixel)

    $graphics.Dispose()
    $graphics = $null

    $directory = Split-Path -Parent $OutputPath
    if ($directory -and -not (Test-Path -LiteralPath $directory)) {
      New-Item -ItemType Directory -Path $directory | Out-Null
    }

    $output.Save($OutputPath, [System.Drawing.Imaging.ImageFormat]::Png)
    Write-Output "Saved $OutputPath ($outputWidth x $outputHeight)"
  }
  finally {
    if ($graphics -ne $null) {
      $graphics.Dispose()
    }
    $output.Dispose()
  }
}
finally {
  $source.Dispose()
}
