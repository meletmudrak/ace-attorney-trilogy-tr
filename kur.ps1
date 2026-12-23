# Ace Attorney Trilogy Türkçe çeviri kurucusu. KUR.bat ve GERI_AL.bat bunu çalıştırır; Windows dışında bir şey gerekmez.
#   KUR.bat ["D:\...\Phoenix Wright Ace Attorney Trilogy"]
#   GERI_AL.bat ["D:\..."]   -> orijinal dosyaları geri koyar
param([string]$Oyun, [switch]$Geri)
$ErrorActionPreference = 'Stop'
try { [Console]::OutputEncoding = New-Object Text.UTF8Encoding $false } catch {}
$AD = 'Phoenix Wright Ace Attorney Trilogy'
$YamaKok = Join-Path $PSScriptRoot 'yama'; $YedekKok = Join-Path $PSScriptRoot 'yedek'
$IO = [IO.File]
$sha = [Security.Cryptography.SHA256]::Create()

function Dur($m) { Write-Host "`nDURDU: $m`nHiçbir dosya değiştirilmedi." -ForegroundColor Yellow; exit 1 }
function Ozet([byte[]]$b) { [BitConverter]::ToString($sha.ComputeHash($b)).Replace('-', '').ToLower() }
function Yol($kok, $r) { Join-Path $kok $r.Replace('/', '\') }

$kd = New-Object Security.Cryptography.Rfc2898DeriveBytes ([Text.Encoding]::ASCII.GetBytes('u8DurGE2')), ([Text.Encoding]::ASCII.GetBytes('6BBGizHE')), 1000
$aes = [Security.Cryptography.Aes]::Create()
$aes.Mode = 'CBC'; $aes.Padding = 'PKCS7'; $aes.KeySize = 128
$aes.Key = $kd.GetBytes(16); $aes.IV = $kd.GetBytes(16)
function Coz([byte[]]$b) { $t = $aes.CreateDecryptor(); , $t.TransformFinalBlock($b, 0, $b.Length) }
function Sifrele([byte[]]$b) { $t = $aes.CreateEncryptor(); , $t.TransformFinalBlock($b, 0, $b.Length) }

# Fark dosyası: deflate( u32 n, n x (u32 yer, u32 boy, u32 ek), ek baytlar ). Her adım: eskiden [yer, boy] kopyala, ardından "ek" bayt ekle.
function Uygula([byte[]]$eski, [string]$fark) {
    $g = New-Object IO.MemoryStream (, $IO::ReadAllBytes($fark))
    $z = New-Object IO.Compression.DeflateStream $g, ([IO.Compression.CompressionMode]::Decompress)
    $c = New-Object IO.MemoryStream; $z.CopyTo($c); $z.Dispose(); $d = $c.ToArray()
    $n = [BitConverter]::ToInt32($d, 0); $ops = New-Object 'int[]' ($n * 3)
    [Buffer]::BlockCopy($d, 4, $ops, 0, $n * 12)
    $p = 4 + 12 * $n; $o = New-Object IO.MemoryStream
    for ($k = 0; $k -lt $ops.Length; $k += 3) {
        $o.Write($eski, $ops[$k], $ops[$k + 1]); $o.Write($d, $p, $ops[$k + 2]); $p += $ops[$k + 2]
    }
    , $o.ToArray()
}

function Oyun-Mu($a) { $a -and [IO.Directory]::Exists([IO.Path]::Combine($a, 'PWAAT_Data')) }
function Oyun-Bul {
    $kok = @()
    foreach ($r in @(@('HKCU:\Software\Valve\Steam', 'SteamPath'), @('HKLM:\SOFTWARE\WOW6432Node\Valve\Steam', 'InstallPath'))) {
        try { $kok += (Get-ItemProperty $r[0]).($r[1]) } catch {}
    }
    $kok += "${env:ProgramFiles(x86)}\Steam"
    foreach ($s in @($kok)) {   # diğer disklerdeki Steam kitaplıkları
        $v = "$s\steamapps\libraryfolders.vdf"
        if ($IO::Exists($v)) { foreach ($m in [regex]::Matches($IO::ReadAllText($v), '"path"\s+"([^"]+)"')) { $kok += $m.Groups[1].Value.Replace('\\', '\') } }
    }
    foreach ($s in $kok) { if ($s) { $a = "$s\steamapps\common\$AD".Replace('/', '\'); if (Oyun-Mu $a) { return $a } } }
    Write-Host "Oyun bulunamadı. Steam'de oyuna sağ tıkla > Yönet > Yerel dosyalara göz at de,"
    Write-Host 'açılan klasörün yolunu buraya yapıştırıp Enter''a bas:'
    return (Read-Host)
}

if (-not $IO::Exists("$YamaKok\liste.json")) { Dur "yama klasörü yok. ZIP'in içinden çalıştırma: önce ZIP'i bir klasöre çıkar." }
if (-not $Oyun) { $Oyun = Oyun-Bul }
$Oyun = "$Oyun".Trim().Trim('"').TrimEnd('\', '/')
if ($Oyun -like '*\PWAAT_Data') { $Oyun = $Oyun.Substring(0, $Oyun.Length - 11) }
if (-not (Oyun-Mu $Oyun)) { Dur "Bu klasörde oyun yok: $Oyun" }
$Oyun = [IO.Path]::GetFullPath($Oyun)
Write-Host "Oyun: $Oyun"
if (Get-Process PWAAT -ErrorAction SilentlyContinue | Where-Object { -not $_.Path -or $_.Path.StartsWith($Oyun, 'OrdinalIgnoreCase') }) { Dur 'Oyun açık. Oyunu kapatıp yeniden dene.' }

$L = ConvertFrom-Json $IO::ReadAllText("$YamaKok\liste.json")
$yaz = New-Object Collections.ArrayList; $i = 0
foreach ($m in $L) {
    $i++; Write-Progress -Activity 'Dosyalar hazırlanıyor' -Status $m.dosya -PercentComplete (100 * $i / $L.Count)
    $p = Yol $Oyun $m.dosya; $yd = Yol $YedekKok $m.dosya
    if ($Geri) {
        if (-not $IO::Exists($yd)) { Dur "Yedek yok: $($m.dosya)`nSteam > Özellikler > Yüklü Dosyalar > doğrula ile de orijinale dönebilirsin." }
        [void]$yaz.Add(@{ yol = $p; veri = $IO::ReadAllBytes($yd) }); continue
    }
    if (-not $IO::Exists($p)) { Dur "Oyunda bulunamadı: $($m.dosya)" }
    $e = $IO::ReadAllBytes($p); $k = Ozet $e
    if ($k -eq $m.yeni) { continue }
    if ($k -ne $m.eski -and $IO::Exists($yd)) {   # çevirinin eski sürümü kurulu: yedekteki orijinalden güncelle
        $e = $IO::ReadAllBytes($yd); $k = Ozet $e
    }
    if ($k -ne $m.eski) { Dur "Beklenmeyen dosya: $($m.dosya)`nBaşka bir yama kurulu olabilir ya da oyun sürümü farklı. Steam > Özellikler > Yüklü Dosyalar > doğrula deyip yeniden dene." }
    try {
        if ($m.sifreli) { $n = Sifrele (Uygula (Coz $e) "$YamaKok\$($m.fark)") } else { $n = Uygula $e "$YamaKok\$($m.fark)" }
        $tamam = (Ozet $n) -eq $m.yeni
    } catch { $tamam = $false }
    if (-not $tamam) { Dur "Fark uygulanamadı: $($m.dosya)`nİndirme bozulmuş olabilir, ZIP'i yeniden indirip dene." }
    [void]$yaz.Add(@{ yol = $p; veri = $n; yedek = $yd; eski = $e })
}
Write-Progress -Activity 'Dosyalar hazırlanıyor' -Completed
if (-not $yaz.Count) { Write-Host 'Türkçe çeviri zaten kurulu.' -ForegroundColor Green; exit 0 }
try {
    foreach ($x in $yaz) {   # önce bütün yedekler
        if ($x.yedek) { [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($x.yedek)); $IO::WriteAllBytes($x.yedek, $x.eski) }
    }
    foreach ($x in $yaz) { $IO::WriteAllBytes($x.yol, $x.veri) }
} catch {
    Write-Host "`nDosya yazılamadı: $($_.Exception.InnerException.Message)`nOyunun kapalı olduğundan emin ol, olmazsa bu dosyaya sağ tıklayıp 'Yönetici olarak çalıştır' de. Yarıda kaldıysa yeniden çalıştırmak tamamlar." -ForegroundColor Yellow
    exit 1
}
if ($Geri) { Write-Host "$($yaz.Count) dosya geri kondu, oyun orijinal hâlinde." -ForegroundColor Green }
else { Write-Host "$($yaz.Count) dosya Türkçeleştirildi. İyi oyunlar!" -ForegroundColor Green }
