$Base = 'D:\Project\ชวกม.2\EDOK_NUI\FOR TEST In EDOK_NUI'
$Pattern = 'V1.*แชท.*11'
$Matches = Get-ChildItem -Path $Base -Recurse -File | Where-Object { $_.Name -match $Pattern }
$Matches | Select-Object -ExpandProperty FullName