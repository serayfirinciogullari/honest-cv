# honest-cv

**CV'ni iş ilanına göre düzenler, ama yapay zekânın bir şey uydurmasına izin vermez. Sonunda ATS uyumlu bir Word ya da PDF dosyası verir.**

Bir yapay zekâdan CV'ni ilana uyarlamasını istersen, hiç kullanmadığın bir aracı ya da kimsenin ölçmediği bir "%40 iyileştirme"yi rahatça ekleyebilir. Bu Claude Code eklentisi senin gerçek CV'nden yola çıkar, eksikleri kendi doldurmak yerine sana sorar. Sonunda da bir script çalıştırıp senin dosyalarında geçmeyen her sayıyı, beceriyi, ismi ve linki işaretler.

[English README](README.md)

![Solda denetim, CV'deki beş uydurma bilgiyi işaretliyor. Sağda tek sayfalık bitmiş CV.](docs/demo.png)

<sub>Solda `check_claims.py`'nin, içine bilerek beş yanlış bilgi konmuş bir CV'deki gerçek çıktısı. Sağda bitmiş PDF. Aday, şirketler ve ilan uydurmadır; bütün dosyalar [`examples`](examples) klasöründe.</sub>

## Ne veriyor

Her başvuru için bir klasör:

- **Eksik raporu**, daha hiçbir şey yazılmadan önce: ilanda istenenlerden hangileri sende var ve nerede, hangileri olabilir (sana sorar), hangileri yok.
- **Seni öne çıkaracak proje fikirleri**: bu eksikleri kapatacak iki üç proje. Şirketin kendi işine benzer ve daha önce yaptıklarından yola çıkar. Her birinde göstermeye değer en küçük hâli ve bugün atacağın ilk adım yazar. Yapmadan CV'ne girmezler. ([örnek](examples/applications/northpine/project_ideas.md))
- **İlana göre düzenlenmiş CV**: en ilgili işler önde, ilanın dilinde, tek sayfa. Asıl CV'ne dokunmaz.
- **Doğruluk denetimi**: yeni CV'de olup senin dosyalarında karşılığı olmayan her şeyin listesi. İlandan gelenleri ayrıca işaretler, çünkü doğru olduğu için değil, ilandan kopyalandığı için yazılmış olabilirler.
- **Hazır, ATS uyumlu dosya**: "Word mü, PDF mi?" diye sorar ve onu verir. Tek sütun, standart bölüm başlıkları, sırayla okunabilen gerçek metin; tablo, resim ve ikon yok. Böylece şirketlerin CV okumak için kullandığı başvuru takip sistemleri (ATS) dosyayı okuyabilir. Bilgisayarın PDF yapamıyorsa nedenini söyler ve Overleaf'te nasıl yapacağını adım adım anlatır.

Cevaplarını hatırlar. Docker kullandığını ve nerede kullandığını söylersen kanıtıyla birlikte kaydeder. Kubernetes'i hiç kullanmadığını söylersen bir daha sormaz, denetim de Kubernetes'in sonraki CV'lerine girmesini engeller.

## Kurulum

Claude Code içinde:

```
/plugin marketplace add serayfirinciogullari/honest-cv
/plugin install honest-cv@honest-cv
```

Python 3 gerekir (yalnızca standart kütüphane). Word dosyası için başka bir şey gerekmez. PDF için bilgisayarındaki Chrome, Edge veya Chromium kullanılır. PDF dosyalarını denetlemek için `pdftotext` gerekir.

## Kullanım

Claude Code'da bir klasör aç, iş ilanını yapıştır ve şunu yaz:

> CV'mi bu ilana göre düzenle

> bu ilanda öne çıkmak için hangi projeyi yapmalıyım?

İlk seferde mevcut CV'ni ister (PDF, Word, LaTeX veya metin) ve bilgi dosyalarını ondan oluşturur.

Denetimi tek başına, başka bir araçla yazılmış bir CV için de çalıştırabilirsin:

```
python check_claims.py --cv yeni_cv.docx --facts gercek_cvm.pdf --posting ilan.txt
```

## ATS uyumlu, ama ATS garantisi değil

Sayfa düzeni bu sistemlerin kolay okuyacağı şekilde hazırlanır. CV'de ilanın kendi terimleri de, senin için doğru oldukları yerde kullanılır. Ama her şirketin sistemi ve ayarları farklıdır, o yüzden hiçbir araç geçeceğine söz veremez. Bu araç arkasında duramayacağın anahtar kelimeler eklemez, dosyaya gizli metin koymaz.

## Denetimin yapamadıkları

Kelimeleri karşılaştırır, anlamı değil. "Yardım ettim"in "yönettim"e dönüştüğünü gerçek bir aracın yanlış işin altına yazıldığını ya da yazıyla yazılmış bir sayının yanlış olduğunu fark etmez. CV, dosyalarından farklı bir dildeyse çevrilen kelimeleri de işaretler. O yüzden göndermeden önce her satırı oku: mülakatta onları sen anlatacaksın.

## Verilerin

CV'n ve cevapların, seçtiğin klasörde, bilgisayarındaki dosyalarda durur. Claude işi yapmak için onları okur, yani Claude Code oturumundaki her şey gibi Anthropic'e gönderilir. Klasör bir git reposuysa eklenti, kişisel verini oraya kaydetmeden önce seni uyarır.

## Neden yaptım

Fikir sosyal medyada gördüğüm bir CV prompt'undan çıktı. Gerçek bir başvuruda kullandım, ters giden yerleri düzelttikçe kurallar değişti: asıl CV'ye dokunulmaz, her becerinin kanıtı olur, "hayır" cevabı unutulmaz. En son denetimi ekledim, çünkü yapay zekâya "uydurma" demek, uydurmadığını kontrol etmekle aynı şey değil.

## Lisans

MIT

---

**Seray Fırıncıoğulları** tarafından yapıldı. Yapay zekâ destekli ürünler geliştiren full-stack developer.
[LinkedIn](https://www.linkedin.com/in/seray-firinciogullari/) · serayfrncol@gmail.com · [Diğer projeler](https://github.com/serayfirinciogullari)
