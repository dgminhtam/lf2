param(
  [Parameter(Mandatory = $true)]
  [string] $ImagePath,

  [string] $MirrorPath,
  [int] $ExpectedWidth = 0,
  [int] $ExpectedHeight = 0,
  [string] $DatPath,
  [string] $ExpectedDatPath,
  [int] $NearBlackThreshold = 8,
  [int] $SampleStep = 1,
  [int] $ExpectedBitsPerPixel = 0,
  [switch] $RequireAlpha,
  [switch] $PureBlackFallback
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
  }
}

function Get-PixelStats {
  param(
    [System.Drawing.Bitmap] $Bitmap,
    [int] $Threshold,
    [int] $Step
  )

  $samples = 0
  $pureBlack = 0
  $nearBlack = 0
  $opaque = 0
  $transparent = 0
  $partialAlpha = 0
  $opaqueNearBlack = 0
  $safeStep = [Math]::Max(1, $Step)
  for ($y = 0; $y -lt $Bitmap.Height; $y += $safeStep) {
    for ($x = 0; $x -lt $Bitmap.Width; $x += $safeStep) {
      $c = $Bitmap.GetPixel($x, $y)
      $samples++
      if ($c.A -eq 0) {
        $transparent++
      }
      elseif ($c.A -lt 255) {
        $partialAlpha++
      }
      else {
        $opaque++
      }

      if ($c.R -eq 0 -and $c.G -eq 0 -and $c.B -eq 0) {
        $pureBlack++
      }
      elseif ($c.R -le $Threshold -and $c.G -le $Threshold -and $c.B -le $Threshold) {
        $nearBlack++
        if ($c.A -gt 0) {
          $opaqueNearBlack++
        }
      }
    }
  }

  [pscustomobject]@{
    Samples = $samples
    Opaque = $opaque
    Transparent = $transparent
    PartialAlpha = $partialAlpha
    HasAlpha = (($transparent + $partialAlpha) -gt 0)
    PureBlack = $pureBlack
    NearBlackNotPure = $nearBlack
    OpaqueNearBlackNotPure = $opaqueNearBlack
    NearBlackThreshold = $Threshold
    SampleStep = $safeStep
  }
}

$resolved = Resolve-Path -LiteralPath $ImagePath
$image = [System.Drawing.Bitmap]::FromFile($resolved)
try {
  $header = Get-BmpHeader -Path $resolved
  $issues = New-Object System.Collections.Generic.List[string]

  if (-not $header) {
    $issues.Add("Runtime sheet is not a BMP file.")
  }
  elseif ($ExpectedBitsPerPixel -gt 0 -and $header.BitsPerPixel -ne $ExpectedBitsPerPixel) {
    $issues.Add("Runtime BMP is $($header.BitsPerPixel)bpp, expected $ExpectedBitsPerPixel`bpp.")
  }
  elseif ($ExpectedBitsPerPixel -eq 0 -and -not $RequireAlpha -and $header.BitsPerPixel -ne 24) {
    $issues.Add("Runtime BMP is $($header.BitsPerPixel)bpp; expected 24bpp for the default LF2 runtime flow.")
  }

  if ($ExpectedWidth -gt 0 -and $image.Width -ne $ExpectedWidth) {
    $issues.Add("Width is $($image.Width), expected $ExpectedWidth.")
  }
  if ($ExpectedHeight -gt 0 -and $image.Height -ne $ExpectedHeight) {
    $issues.Add("Height is $($image.Height), expected $ExpectedHeight.")
  }

  $mirrorInfo = $null
  if ($MirrorPath) {
    if (-not (Test-Path -LiteralPath $MirrorPath)) {
      $issues.Add("Mirror file does not exist: $MirrorPath")
    }
    else {
      $mirror = [System.Drawing.Bitmap]::FromFile((Resolve-Path -LiteralPath $MirrorPath))
      try {
        $mirrorHeader = Get-BmpHeader -Path $MirrorPath
        $mirrorStats = Get-PixelStats -Bitmap $mirror -Threshold $NearBlackThreshold -Step $SampleStep
        $mirrorInfo = [pscustomobject]@{
          Width = $mirror.Width
          Height = $mirror.Height
          BitsPerPixel = if ($mirrorHeader) { $mirrorHeader.BitsPerPixel } else { $null }
          Alpha = [pscustomobject]@{
            HasAlpha = $mirrorStats.HasAlpha
            Transparent = $mirrorStats.Transparent
            PartialAlpha = $mirrorStats.PartialAlpha
          }
        }
        if ($mirror.Width -ne $image.Width -or $mirror.Height -ne $image.Height) {
          $issues.Add("Mirror dimensions do not match runtime sheet.")
        }
        if ($header -and $mirrorHeader -and $mirrorHeader.BitsPerPixel -ne $header.BitsPerPixel) {
          $issues.Add("Mirror bit depth $($mirrorHeader.BitsPerPixel)bpp does not match runtime sheet $($header.BitsPerPixel)bpp.")
        }
        if ($RequireAlpha -and -not $mirrorStats.HasAlpha) {
          $issues.Add("Mirror sheet has no transparent/partial-alpha samples.")
        }
      }
      finally {
        $mirror.Dispose()
      }
    }
  }

  $datLine = $null
  if ($DatPath -and (Test-Path -LiteralPath $DatPath)) {
    $datLine = (Get-Content -LiteralPath $DatPath | Where-Object { $_ -match 'file\(' -and (!$ExpectedDatPath -or $_ -like "*$ExpectedDatPath*") } | Select-Object -First 1)
    if ($null -ne $datLine) {
      $datLine = [string]$datLine
    }
    if ($ExpectedDatPath -and -not $datLine) {
      $issues.Add("Expected DAT path not found: $ExpectedDatPath")
    }
  }

  $stats = Get-PixelStats -Bitmap $image -Threshold $NearBlackThreshold -Step $SampleStep
  if ($RequireAlpha -and -not $stats.HasAlpha) {
    $issues.Add("Runtime sheet has no transparent/partial-alpha samples.")
  }
  $expectsPureBlackRuntime = $PureBlackFallback -or (-not $RequireAlpha -and ($ExpectedBitsPerPixel -eq 0 -or $ExpectedBitsPerPixel -eq 24))
  if ($expectsPureBlackRuntime -and $stats.NearBlackNotPure -gt 0) {
    $issues.Add("Near-black non-pure background samples found in pure-black runtime output: $($stats.NearBlackNotPure).")
  }

  [pscustomobject]@{
    ImagePath = $resolved.Path
    Width = $image.Width
    Height = $image.Height
    BitsPerPixel = if ($header) { $header.BitsPerPixel } else { $null }
    Compression = if ($header) { $header.Compression } else { $null }
    Mirror = $mirrorInfo
    DatLine = $datLine
    PixelStats = $stats
    Pass = ($issues.Count -eq 0)
    Issues = @($issues)
  } | ConvertTo-Json -Depth 5
}
finally {
  $image.Dispose()
}
