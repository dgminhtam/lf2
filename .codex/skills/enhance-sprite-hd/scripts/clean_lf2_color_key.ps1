param(
  [Parameter(Mandatory = $true)]
  [string] $InputPath,

  [Parameter(Mandatory = $true)]
  [string] $OutputPath,

  [int] $Threshold = 8,
  [string] $Format = "Png"
)

$ErrorActionPreference = "Stop"

Add-Type -AssemblyName System.Drawing

function Resolve-ImageFormat {
  param([string] $Name)

  switch ($Name.ToLowerInvariant()) {
    "bmp" { return [System.Drawing.Imaging.ImageFormat]::Bmp }
    "png" { return [System.Drawing.Imaging.ImageFormat]::Png }
    default { throw "Unsupported format '$Name'. Use Png or Bmp." }
  }
}

$source = [System.Drawing.Bitmap]::FromFile((Resolve-Path -LiteralPath $InputPath))
try {
  $output = New-Object System.Drawing.Bitmap $source.Width, $source.Height, ([System.Drawing.Imaging.PixelFormat]::Format24bppRgb)
  $cleaned = 0
  $kept = 0

  for ($y = 0; $y -lt $source.Height; $y++) {
    for ($x = 0; $x -lt $source.Width; $x++) {
      $c = $source.GetPixel($x, $y)
      if ($c.R -le $Threshold -and $c.G -le $Threshold -and $c.B -le $Threshold) {
        $output.SetPixel($x, $y, [System.Drawing.Color]::Black)
        $cleaned++
      }
      else {
        $output.SetPixel($x, $y, [System.Drawing.Color]::FromArgb($c.R, $c.G, $c.B))
        $kept++
      }
    }
  }

  $directory = Split-Path -Parent $OutputPath
  if ($directory -and -not (Test-Path -LiteralPath $directory)) {
    New-Item -ItemType Directory -Path $directory | Out-Null
  }

  $output.Save($OutputPath, (Resolve-ImageFormat -Name $Format))
  [pscustomobject]@{
    OutputPath = $OutputPath
    Width = $source.Width
    Height = $source.Height
    Threshold = $Threshold
    PixelsFlattenedToBlack = $cleaned
    PixelsKept = $kept
  } | ConvertTo-Json
}
finally {
  if ($output -ne $null) {
    $output.Dispose()
  }
  $source.Dispose()
}
