Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime]
$null = [Windows.Graphics.Imaging.SoftwareBitmap,Windows.Foundation.UniversalApiContract,ContentType=WindowsRuntime]
$null = [Windows.Media.Ocr.OcrEngine,Windows.Foundation.UniversalApiContract,ContentType=WindowsRuntime]
$asTask = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 } | Select-Object -First 1
function Await($op) {
  $task = $asTask.MakeGenericMethod($op.GetType().GenericTypeArguments[0]).Invoke($null, @($op))
  $task.GetAwaiter().GetResult()
}
$files = Get-ChildItem 'C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels' -Filter '*.jpeg' | Sort-Object Name
foreach($f in $files){
  try {
    $sf = Await([Windows.Storage.StorageFile]::GetFileFromPathAsync($f.FullName))
    $stream = Await($sf.OpenAsync([Windows.Storage.FileAccessMode]::Read))
    $decoder = Await([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream))
    $bmp = Await($decoder.GetSoftwareBitmapAsync())
    $engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
    $result = Await($engine.RecognizeAsync($bmp))
    $text = ($result.Text -replace '\s+', ' ').Trim()
    Write-Output ('FILE: ' + $f.Name)
    Write-Output ($text.Substring(0, [Math]::Min(200, $text.Length)))
  } catch {
    Write-Output ('FILE: ' + $f.Name)
    Write-Output ('ERR: ' + $_.Exception.Message)
  }
}
