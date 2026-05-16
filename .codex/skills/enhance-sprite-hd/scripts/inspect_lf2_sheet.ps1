param(
  [Parameter(Mandatory = $true)]
  [string] $ImagePath,

  [string] $DatPath,
  [string] $ReferencePattern,
  [int] $NearBlackThreshold = 8,
  [int] $SampleStep = 1
)

$ErrorActionPreference = "Stop"

Add-Type -AssemblyName System.Drawing

function Get-BmpHeader {
  param([string] $Path)

  $bytes = [System.IO.File]::ReadAllBytes((Resolve-Path -LiteralPath $Path))
  if ($bytes.Length -lt 54 -or [Text.Encoding]::ASCII.GetString($bytes, 0, 2) -ne "BM") {
    return $null
  }

  [pscustomobject]@{
    BitsPerPixel = [BitConverter]::ToUInt16($bytes, 28)
    Compression = [BitConverter]::ToUInt32($bytes, 30)
    PixelOffset = [BitConverter]::ToUInt32($bytes, 10)
  }
}

function Get-ColorKeyStats {
  param(
    [System.Drawing.Bitmap] $Bitmap,
    [int] $Threshold,
    [int] $Step
  )

  $sample = 0
  $pureBlack = 0
  $nearBlack = 0
  $nonBlack = 0
  $safeStep = [Math]::Max(1, $Step)

  for ($y = 0; $y -lt $Bitmap.Height; $y += $safeStep) {
    for ($x = 0; $x -lt $Bitmap.Width; $x += $safeStep) {
      $c = $Bitmap.GetPixel($x, $y)
      $sample++
      if ($c.R -eq 0 -and $c.G -eq 0 -and $c.B -eq 0) {
        $pureBlack++
      }
      elseif ($c.R -le $Threshold -and $c.G -le $Threshold -and $c.B -le $Threshold) {
        $nearBlack++
      }
      else {
        $nonBlack++
      }
    }
  }

  [pscustomobject]@{
    Samples = $sample
    PureBlack = $pureBlack
    NearBlackNotPure = $nearBlack
    NonBlack = $nonBlack
    NearBlackThreshold = $Threshold
    SampleStep = $safeStep
  }
}

function Get-DatLine {
  param(
    [string] $Path,
    [string] $Pattern
  )

  if (-not $Path -or -not (Test-Path -LiteralPath $Path)) {
    return $null
  }

  $lines = Get-Content -LiteralPath $Path
  if ($Pattern) {
    $line = $lines | Where-Object { $_ -match $Pattern } | Select-Object -First 1
    if ($null -ne $line) {
      return [string]$line
    }
    return $null
  }

  $line = $lines | Where-Object { $_ -match 'file\(' } | Select-Object -First 1
  if ($null -ne $line) {
    return [string]$line
  }
  return $null
}

$resolved = Resolve-Path -LiteralPath $ImagePath
$bitmap = [System.Drawing.Bitmap]::FromFile($resolved)
try {
  $bmpHeader = Get-BmpHeader -Path $resolved
  $stats = Get-ColorKeyStats -Bitmap $bitmap -Threshold $NearBlackThreshold -Step $SampleStep
  $datLine = Get-DatLine -Path $DatPath -Pattern $ReferencePattern

  [pscustomobject]@{
    ImagePath = $resolved.Path
    Width = $bitmap.Width
    Height = $bitmap.Height
    PixelFormat = $bitmap.PixelFormat.ToString()
    BmpBitsPerPixel = if ($bmpHeader) { $bmpHeader.BitsPerPixel } else { $null }
    BmpCompression = if ($bmpHeader) { $bmpHeader.Compression } else { $null }
    DatLine = $datLine
    ColorKey = $stats
  } | ConvertTo-Json -Depth 4
}
finally {
  $bitmap.Dispose()
}
