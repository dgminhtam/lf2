param(
  [Parameter(Mandatory = $true)]
  [string] $InputPath,

  [Parameter(Mandatory = $true)]
  [string] $OutputPath
)

$ErrorActionPreference = "Stop"

Add-Type -AssemblyName System.Drawing

function Get-ImageFormat {
  param([string] $Path)

  switch ([System.IO.Path]::GetExtension($Path).ToLowerInvariant()) {
    ".bmp" { return [System.Drawing.Imaging.ImageFormat]::Bmp }
    ".png" { return [System.Drawing.Imaging.ImageFormat]::Png }
    default { return [System.Drawing.Imaging.ImageFormat]::Png }
  }
}

$source = [System.Drawing.Bitmap]::FromFile((Resolve-Path -LiteralPath $InputPath))
try {
  $output = New-Object System.Drawing.Bitmap $source.Width, $source.Height, ([System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
  $graphics = [System.Drawing.Graphics]::FromImage($output)
  try {
    $graphics.CompositingMode = [System.Drawing.Drawing2D.CompositingMode]::SourceCopy
    $graphics.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::NearestNeighbor
    $graphics.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::None
    $graphics.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::Half
    $graphics.DrawImage($source, 0, 0, $source.Width, $source.Height)

    $directory = Split-Path -Parent $OutputPath
    if ($directory -and -not (Test-Path -LiteralPath $directory)) {
      New-Item -ItemType Directory -Path $directory | Out-Null
    }

    $output.Save($OutputPath, (Get-ImageFormat -Path $OutputPath))
    Write-Output "Saved $OutputPath ($($source.Width) x $($source.Height), 32bpp ARGB working image)"
  }
  finally {
    $graphics.Dispose()
    $output.Dispose()
  }
}
finally {
  $source.Dispose()
}
