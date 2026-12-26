# PROJET KARINE v0 — telechargeur (Windows, PowerShell)
# Va chercher le moteur et le modele AUX SOURCES OFFICIELLES, puis verifie
# l'empreinte SHA256 du modele contre celle publiee par Hugging Face.
# Aucun fichier de BLGV n'est requis pour cette etape : tout vient des sources.
$ErrorActionPreference = "Stop"
$racine = Split-Path -Parent $MyInvocation.MyCommand.Path
$moteurDir = Join-Path $racine "moteur"
$modeleDir = Join-Path $racine "modeles"
New-Item -ItemType Directory -Force -Path $moteurDir, $modeleDir | Out-Null

# 1) KoboldCpp (moteur, depot officiel LostRuins)
$moteur = Join-Path $moteurDir "koboldcpp.exe"
if (-not (Test-Path $moteur)) {
    Write-Host "Telechargement de KoboldCpp (source officielle GitHub)..."
    Invoke-WebRequest -Uri "https://github.com/LostRuins/koboldcpp/releases/latest/download/koboldcpp.exe" -OutFile $moteur
} else { Write-Host "KoboldCpp deja present." }

# 2) Modele Dolphin Venice 24B IQ3_M (GGUF, depot bartowski sur Hugging Face)
#    Choix par defaut : environ 10 Go, rentre dans une carte graphique de 12 Go.
#    Variante qualite (grosses cartes) : remplacer le nom du fichier ci-dessous
#    par cognitivecomputations_Dolphin-Mistral-24B-Venice-Edition-Q4_K_M.gguf
$repo = "bartowski/cognitivecomputations_Dolphin-Mistral-24B-Venice-Edition-GGUF"
$fichier = "cognitivecomputations_Dolphin-Mistral-24B-Venice-Edition-IQ3_M.gguf"
$modele = Join-Path $modeleDir $fichier
if (-not (Test-Path $modele)) {
    Write-Host "Telechargement du modele (environ 10 Go, source officielle Hugging Face)..."
    Invoke-WebRequest -Uri "https://huggingface.co/$repo/resolve/main/$fichier" -OutFile $modele
} else { Write-Host "Modele deja present." }

# 3) Verification SHA256 contre l'empreinte publiee par Hugging Face
try {
    $api = Invoke-RestMethod -Uri "https://huggingface.co/api/models/$repo"
    $sib = $api.siblings | Where-Object { $_.rfilename -eq $fichier }
    $attendu = $null
    if ($sib -and $sib.lfs) { $attendu = $sib.lfs.oid }
    if ($attendu) {
        $reel = (Get-FileHash -Algorithm SHA256 $modele).Hash.ToLower()
        if ($reel -eq $attendu.ToLower()) { Write-Host "SHA256 du modele : CONFORME a la source." }
        else { Write-Warning "SHA256 DIFFERENT de la source — fichier suspect, ne pas utiliser." }
    } else { Write-Warning "Empreinte introuvable via l'API — verification sautee." }
} catch { Write-Warning "Verification SHA256 impossible (API injoignable) — elle sera a refaire." }

Write-Host ""
Write-Host "Termine. Prochaines etapes : voir LISEZ-MOI.md"
