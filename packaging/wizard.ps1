Add-Type -AssemblyName System.Drawing
$root=Split-Path $PSScriptRoot
$icon=[Drawing.Icon]::new("$root\static\EcoScan.ico",256,256)
foreach($w in 328,110) {
  $h=if($w -eq 328){628}else{110}
  $bmp=[Drawing.Bitmap]::new($w,$h,[Drawing.Imaging.PixelFormat]::Format24bppRgb)
  $g=[Drawing.Graphics]::FromImage($bmp)
  $g.SmoothingMode='AntiAlias'
  $g.InterpolationMode='HighQualityBicubic'
  $g.Clear([Drawing.Color]::White)
  if($w -eq 328) {
    $g.Clear([Drawing.ColorTranslator]::FromHtml('#e2f9ef'))
    $pen=[Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml('#ace9d2'),3)
    foreach($r in 130,160,190,220){$g.DrawEllipse($pen,164-$r,300-$r,2*$r,2*$r)}
    $g.DrawImage($icon.ToBitmap(),76,212,176,176)
  } else { $g.DrawImage($icon.ToBitmap(),7,7,96,96) }
  $bmp.Save("$root\build\wizard$w.bmp",[Drawing.Imaging.ImageFormat]::Bmp)
  $g.Dispose()
  $bmp.Dispose()
}
$icon.Dispose()
