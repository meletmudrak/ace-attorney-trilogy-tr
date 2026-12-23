# python menu.py check|write  -> menu/text dosyalarindaki yama eksikleri (bolum adlari, ayar aciklamalari)
import sys,os,io,re,shutil
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import binfmt,conv
from extract import R
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def kisim(p,t): return f'{p}. Bölüm: {t}'
def parts(text):
    d={}
    for ln in text.strip().split('\n'):
        i,v=ln.split('|',1); d[int(i)]=v
    return d
G1=parts("""6|1. Gün - Soruşturma
9|Gumshoe'ya Çapraz Sorgu
10|April'a Çapraz Sorgu
11|Saat Cinayeti Vuruyor
12|Bayan May'in Oda Servisi
14|Bluecorp Soruşturması
16|Redd'e Çapraz Sorgu
17|Telefon Dinleme
20|1. Gün - Soruşturma
21|Global Stüdyoları
22|Birinci Stüdyo
38|1. Gün - Soruşturma
56|1. Gün - Soruşturma
59|2. Gün - Duruşma, Kısım 1-1
61|2. Gün - Duruşma, Kısım 1-2
63|2. Gün - Duruşma, Kısım 2
68|3. Gün - Duruşma, Kısım 1
70|3. Gün - Duruşma, Kısım 2
74|Son Gün - Duruşma, Kısım 1
76|Son Gün - Duruşma, Kısım 2
78|Son Gün - Duruşma, Kısım 3""")
G2=parts("""0|Açılış
1|Kısım 1-1: Duruşma
2|Gumshoe'ya Çapraz Sorgu
3|Kısım 1-2: Duruşma
4|Richard'a Çapraz Sorgu
5|Duruşma Sona Erdi
6|Açılış
7|Kısım 1: Soruşturma
8|Kurain'i İncelemek
9|Kısım 2-1: Duruşma
10|Gumshoe'ya Çapraz Sorgu
11|Kısım 2-2: Duruşma
12|Lotta'nın Fotoğrafı
13|Kısım 3: Soruşturma
14|Kutsal Urna
15|Psiko-Kilit
16|Kısım 4-1: Duruşma
17|Ini'ye Çapraz Sorgu
18|Kısım 4-2: Duruşma
19|Kazanın Gerçeği
20|Duruşma Sona Erdi
21|Açılış
22|Kısım 1: Soruşturma
23|Sirk Sanatçıları
24|Kısım 2-1: Duruşma
25|Ben ve Trilo'ya Çapraz Sorgu
26|Kısım 2-2: Duruşma
27|Lawrence'a Çapraz Sorgu
28|Kısım 3: Soruşturma
29|Max G. Büstü
30|Psiko-Kilit
31|Kısım 4-1: Duruşma
32|Ken'e Çapraz Sorgu
33|Kısım 4-2: Duruşma
34|Cinayet Sebebi
35|Duruşma Sona Erdi
36|Açılış
37|Kısım 1-1: Soruşturma
38|Kısım 1-2: Soruşturma
39|Otelde Soruşturma
40|Kısım 2-1: Duruşma
41|Tutuklama Nedeni
42|Wendy'ye Çapraz Sorgu
43|Kısım 2-2: Duruşma
44|Adrian'a Çapraz Sorgu 1
45|Adrian'a Çapraz Sorgu 2
46|Kısım 3-1: Soruşturma
47|Odanın Gizemi
48|İzleyen Gözler
49|Kısım 3-2: Soruşturma
50|Suç Neden Üstüne Atıldı
51|Kısım 4-1: Duruşma
52|Görülen Komi
53|Oyuncak Ayı
54|Kısım 4-2: Duruşma
55|Suikastçının Müşterisi
56|Güvenilir Bir Müşteri
57|Duruşma Sona Erdi""")
G3=parts("""0|Açılış
1|Kısım 1-1: Duruşma
2|Phoenix'e Çapraz Sorgu
3|Kısım 1-2: Duruşma
4|Dahlia'ya Çapraz Sorgu
5|6 Ay Önce Olanlar
6|Duruşma Sona Erdi
7|Açılış
8|Kısım 1: Soruşturma
10|Kısım 2: Duruşma
11|Luke'a Çapraz Sorgu
12|Ron'a Çapraz Sorgu
13|Kısım 3: Soruşturma
14|Bir Cinayet Davası
15|Kutsal Urna
16|Kısım 4-1: Duruşma
17|Zile Kim Bastı?
18|Kısım 4-2: Duruşma
19|Cinayet Sebebi
20|Duruşma Sona Erdi
21|Açılış
22|Kısım 1: Soruşturma
23|Jean Armstrong'un Sırrı
24|Kısım 2: Duruşma
25|Victor'a Çapraz Sorgu
26|Son Hesaplaşma
27|Kısım 3: Soruşturma
29|Glen'in Dertleri
30|Kısım 4-1: Duruşma
31|Jean'e Çapraz Sorgu
32|Kısım 4-2: Duruşma
33|Furio'ya Çapraz Sorgu
34|Kurban ve Ben
35|Duruşma Sona Erdi
36|Açılış
37|Kısım 1-1: Duruşma
38|Melissa'ya Çapraz Sorgu
39|Kısım 1-2: Duruşma
40|Beş Yıl Önce
41|Terry'ye Çapraz Sorgu
42|Duruşma Sona Erdi
43|Açılış
44|Kısım 1-1: Soruşturma
45|Tapınağı İncelemek
46|Kısım 1-2: Soruşturma
47|Korkmuştum
48|Kısım 2-1: Duruşma
49|Bikini'ye Çapraz Sorgu
50|Silahın Yeri
51|Kısım 2-2: Duruşma
52|Kayıp 15 Dakika
53|Kısım 3-1: Soruşturma
54|İç Tapınak
55|Kısım 3-2: Soruşturma
56|Gizli Silah
57|Morgan'ın Mektubu
58|Kısım 4-1: Duruşma
59|Kardaki İzler
60|Cesedi Taşımak
61|Kısım 4-2: Duruşma
62|Kısım 4-3: Duruşma
63|Kanlı Harfler
64|Suç Anı
65|Duruşma Sona Erdi""")
OPT={}
for i,b in ((27,'B'),(28,'B'),(29,'×'),(30,'○')): OPT[i]=f'Metin atlama ayarlarını değiştir.|(Metni atlamak için {b} tuşunu basılı tut.)'
for i,b in ((35,'A'),(36,'A'),(37,'○'),(38,'×')): OPT[i]=f'Oyun dilini seç.|Dili ayarlamak için {b} tuşuna bas.'
for i,b in ((46,'A'),(47,'A'),(48,'○'),(49,'×')): OPT[i]=f'Dil ayarı değişti. O sürümün kayıtlarına|geçmek için farklı bir dil seç.|{b} tuşu: Tamam'
JOBS={'chapter_name_gs1_u.bin':G1,'chapter_name_gs2_u.bin':G2,'chapter_name_gs3_u.bin':G3,'option_text_u.bin':OPT}
GAL=[('Kutsal Vazo','Kutsal Urna'),('Ruh Kilitleri','Psiko-Kilitler'),('Ruh Kilidi','Psiko-Kilit'),('Fey Malikânesi','Fey Köşkü'),('Malikânesi','Malikanesi'),
('Belboy Görüldü','Görülen Komi'),('Güvenilir Bir Müvekkil','Güvenilir Bir Müşteri'),('Kahramanların Yeni Kahramanı','Kahramanların Yeni Kahramanı'),
('Cennet Salonu','Cennet Köşkü'),('Lordly Terzisi','Lordly Tailor'),("Mask☆DeMasque'ın Sığınağı","Mask☆DeMasque'ın İni"),('Hazakura Tapınağı, Ana Salon','Hazakura Tapınağı, Ana Bina'),
("KB Güvenlik, CEO'nun Ofisi","KB Güvenlik, CEO'nun Odası"),('Güvenlik Görevlisi Ofisi','Güvenlik Görevlisi Odası'),('Kriminal İşler Şb.','Cinayet Masası'),('Atmey Dedektiflik Ajansı','Atmey Dedektiflik Bürosu'),
('Blue Screens A.Ş.','Blue Screens, Inc.'.replace(',','\uff0c')),('Trés Bien','Tres Bien')]
if __name__=='__main__':
    os.makedirs(W+'/backup/menu',exist_ok=True)
    for f,d in JOBS.items():
        p=R+'menu/text/'+f; bk=W+'/backup/menu/'+f
        if not os.path.exists(bk): shutil.copy2(p,bk)
        e=binfmt.load(bk); ids={i for i,_ in e}; assert set(d)<=ids
        new=[]
        for i,s in e:
            if i in d:
                v=','.join(conv.to_game(x) for x in d[i].split('|'))
                if s.count(',')!=v.count(','): print('SATIR FARKI',f,i,conv.to_view(s),'->',d[i])
                s=v
            new.append((i,s))
        if sys.argv[1]=='write': binfmt.save(p,new)
        left=[(i,conv.to_view(s)) for i,s in new if re.search(r'\b(the|Trial|Investigation|Part|Cross|Day|of|Adjourned|Opening)\b',conv.to_view(s))]
        print(f,len(d),'cevrildi, kalan ingilizce:',left, 'en uzun',max((len(x) for i in d for x in d[i].split('|')),default=0),'orijinalde',max(len(x) for i,s in e for x in s.split(',')))
    f='gallery_text_u.bin'; p=R+'menu/text/'+f; bk=W+'/backup/menu/'+f
    if not os.path.exists(bk): shutil.copy2(p,bk)
    n=0; new=[]
    for i,t in binfmt.load(bk):
        u=t
        for a,b in GAL: u=u.replace(conv.to_game(a),conv.to_game(b))
        assert u.count(',')==t.count(','); n+=u!=t; new.append((i,u))
    if sys.argv[1]=='write': binfmt.save(p,new)
    print(f,'esitlenen',n)
