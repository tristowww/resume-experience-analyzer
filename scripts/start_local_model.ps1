$ErrorActionPreference='Stop'
$assetRoot=Join-Path $env:LOCALAPPDATA 'ResumeExperienceAnalyzer/model'
$runtime=Join-Path $assetRoot 'runtime/llama-server.exe'
$weights=Join-Path $assetRoot 'qwen2.5-1.5b-instruct-q4_k_m.gguf'
if(!(Test-Path -LiteralPath $runtime) -or !(Test-Path -LiteralPath $weights)){throw 'Run python scripts/setup_local_model.py on this computer first.'}
$expectedModel='6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e'
if((Get-FileHash -LiteralPath $weights -Algorithm SHA256).Hash.ToLower() -ne $expectedModel){throw 'Model checksum differs. Nothing was started.'}
$archive=Join-Path $assetRoot 'llama-runtime.zip'
if(!(Test-Path -LiteralPath $archive) -or (Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash.ToLower() -ne '3aa7046f1b310c404418625d4e7e7b057c2d0e0eef5557925561381373d8f026'){throw 'Runtime archive checksum differs. Rerun the verified setup before starting.'}
try{
 $status=Invoke-RestMethod -Uri 'http://127.0.0.1:4193/v1/models' -TimeoutSec 2
 if(@($status.data|Where-Object id -eq 'resume-local').Count){Write-Output 'The local resume model is already running.';exit 0}
 throw 'Another model is using port4193. It was left untouched.'
}catch{
 if($_.Exception.Message -like 'Another model*'){throw}
}
$arguments=@('-m',('"'+$weights+'"'),'--host','127.0.0.1','--port','4193','-c','4096','--parallel','1','--threads','4','--n-gpu-layers','0','--offline','--no-webui','--no-cache-prompt','--alias','resume-local','--log-verbosity','1')
$process=Start-Process -FilePath $runtime -ArgumentList $arguments -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $assetRoot 'model-stdout.log') -RedirectStandardError (Join-Path $assetRoot 'model-stderr.log')
Write-Output "Started local model process $($process.Id) on127.0.0.1:4193. It uses no API key."
