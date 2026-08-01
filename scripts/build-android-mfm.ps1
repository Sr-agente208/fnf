# Builds the FNF v0.8.4 Android app, then creates an installable MFM mod package.
$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
git submodule update --init --recursive
python tools/migrate_mfm_legacy.py
lime test android @args
