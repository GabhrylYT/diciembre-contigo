# Publica los dos calendarios: regenera docs/, sube a GitHub y publica en Netlify.
# Uso:  .\publicar.ps1 "mensaje del commit"
# Requiere haber hecho "netlify login" una vez en esta computadora.
param([string]$Mensaje = "Cambios")

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

# Los IDs de sitio no son secretos: identifican el sitio, no dan acceso.
$SITIOS = @(
    @{ nombre = "Valerie";    id = "c4df072a-2dde-43ab-989f-86a95c4069e8"; dir = "docs/valerie" },
    @{ nombre = "Breanyelys"; id = "0961bb48-8213-4cc8-9825-30cd3fdc893a"; dir = "docs/breanyelys" }
)

Write-Host "`n[1/3] Regenerando las paginas..." -ForegroundColor Cyan
$env:PYTHONUTF8 = "1"
python generador/construir.py

Write-Host "`n[2/3] Subiendo a GitHub..." -ForegroundColor Cyan
git add -A
if (git status --porcelain) {
    git commit -m $Mensaje
    git push origin main
} else {
    Write-Host "    (no hay cambios que subir)"
}

Write-Host "`n[3/3] Publicando en Netlify..." -ForegroundColor Cyan
foreach ($s in $SITIOS) {
    Write-Host "    $($s.nombre)..."
    netlify deploy --prod --dir $s.dir --site $s.id --no-build
}

Write-Host "`nListo:" -ForegroundColor Green
Write-Host "  https://valerie-contigo.netlify.app"
Write-Host "  https://para-breanyelys.netlify.app"
Write-Host "`nSi tocaste supabase/functions/, avisame para redesplegar las funciones." -ForegroundColor Yellow
