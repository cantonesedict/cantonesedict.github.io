< /res/rules/boilerplate.cmdr
< /res/rules/syntax.cmdr

OrdinaryDictionaryReplacement: #.properties-override
- queue_position: AFTER #.boilerplate.properties-override
- apply_mode: SEQUENTIAL
* %title --> Index of Cantonese terms by Jyutping
* %date-modified --> 2026-11-30
* %copyright-prior-years --> 2023--
* %meta-description --> searchable index of Cantonese terms by Jyutping

OrdinaryDictionaryReplacement: #.no-black-serif-note
- queue_position: AFTER #.boilerplate.footer
* %black-serif-note -->

%%%

#{.modern} %title

||||{.modern .input-container}
--
<label for="filter">__Filter for Jyutping/Term:__</label>
<input type="text" id="filter" oninput="applyFilter()" placeholder="(tones are ignored)" lang="zh-Hant">
--
<noscript>
--
**JavaScript is required for filter to work.**
--
</noscript>
||||

u<``<script>
function normaliseString(str)
{
  return str.toLowerCase().trim().replace(/[^\S\n]+/g, ' ');
}

function matchJyutping(filterString, jyutping)
{
  let tonelessJyutping = jyutping.replace(/[0-9-]/g, '');
  let tonelessFilterString = filterString.replace(/[0-9-]/g, '');
  return tonelessJyutping.indexOf(tonelessFilterString) > -1;
}

function matchTerm(filterString, term)
{
  return term.indexOf(filterString) > -1;
}

function applyFilter()
{
  let filterElement = document.getElementById('filter');
  let filterString = normaliseString(filterElement.value);

  for (const rowElement of document.querySelectorAll('tbody tr'))
  {
    let cellElements = rowElement.getElementsByTagName('td');
    let jyutping = normaliseString(cellElements[0].textContent);
    let term = normaliseString(cellElements[1].textContent);

    let isJyutpingMatch = matchJyutping(filterString, jyutping);
    let isTermMatch = matchTerm(filterString, term);
    rowElement.style.display = (isJyutpingMatch || isTermMatch) ? '' : 'none';
  }
}

window.onload = applyFilter;
</script>``>

<## terms-table ##>
||||{.wide}
''{.modern}
|^
  //
    ; Jyutping
    ; Term
|:
  //
    , a1
    , [吖](/entries/aa#cantonese-吖)
  //
    , a1 maa3
    , [吖嘛](/entries/aa#cantonese-吖嘛)
  //
    , a3
    , [啊~(final)](/entries/aa#cantonese-啊-final)
  //
    , a4
    , [呀~(particle)](/entries/aa#cantonese-呀-particle)
  //
    , a6 maa5
    , [啊嘛](/entries/aa#cantonese-啊嘛)
  //
    , aa1
    , [吖](/entries/aa#cantonese-吖)
  //
    , aa3
    , [啊~(final)](/entries/aa#cantonese-啊-final)
  //
    , aa3
    , [啊~(list)](/entries/aa#cantonese-啊-list)
  //
    , aa3 caan3
    , [阿燦](/entries/caan#cantonese-阿燦)
  //
    , aa3 ze2-1
    , [阿姐](/entries/ze#cantonese-阿姐)
  //
    , aa3 zi1 aa3 zo1
    , [阿吱阿咗](/entries/zo#cantonese-阿吱阿咗)
  //
    , aa6
    , [呀~(ten)](/entries/aa#cantonese-呀-ten)
  //
    , aa6 maa5
    , [啊嘛](/entries/aa#cantonese-啊嘛)
  //
    , aai3
    , [嗌](/entries/aai#cantonese-嗌)
  //
    , aak1
    , [呃](/entries/aak#cantonese-呃)
  //
    , aak3-2
    , [鈪](/entries/aak#cantonese-鈪)
  //
    , aan3
    , [晏](/entries/aan#cantonese-晏)
  //
    , aan3 zau3
    , [晏晝](/entries/aan#cantonese-晏晝)
  //
    , aang1
    , [罌](/entries/aang#cantonese-罌)
  //
    , aap3-2
    , [鴨](/entries/aap#cantonese-鴨)
  //
    , aau2
    , [拗](/entries/aau#cantonese-拗)
  //
    , aau3
    , [詏](/entries/aau#cantonese-詏)
  //
    , ai1 ja4
    , [哎吔~(pain)](/entries/ai#cantonese-哎吔-pain)
  //
    , ai1 jaa1
    , [哎吔~(indignation)](/entries/ai#cantonese-哎吔-indignation)
  //
    , am2
    , [揞](/entries/am#cantonese-揞)
  //
    , am3 syun3
    , [暗算](/entries/am#cantonese-暗算)
  //
    , ang2
    , [㾘](/entries/ang#cantonese-㾘)
  //
    , ap1
    , [洽](/entries/ap#cantonese-洽)
  //
    , au3 nai4
    , [漚泥](/entries/au#cantonese-漚泥)
  //
    , baak6 zong6
    , [白撞](/entries/zong#cantonese-白撞)
  //
    , baak6 zong6 jyu5
    , [白撞雨](/entries/zong#cantonese-白撞雨)
  //
    , baau3 caak3
    , [爆坼](/entries/caak#cantonese-爆坼)
  //
    , bai3 ai3
    , [閉翳](/entries/ai#cantonese-閉翳)
  //
    , bai6 gaa1 fo2
    , [弊家伙](/entries/fo#cantonese-弊家伙)
  //
    , biu1 ceng1
    , [標青](/entries/cing#cantonese-標青)
  //
    , bok1 bok1 ceoi3
    , [扑扑脆](/entries/ceoi#cantonese-扑扑脆)
  //
    , bong1 can3
    , [幫襯](/entries/can#cantonese-幫襯)
  //
    , caa1
    , [叉](/entries/caa#cantonese-叉)
  //
    , caa1
    , [差](/entries/caa#cantonese-差)
  //
    , caa1 siu1
    , [叉燒](/entries/caa#cantonese-叉燒)
  //
    , caa4
    , [搽~(spread)](/entries/caa#cantonese-搽-spread)
  //
    , caa4 zau2
    , [茶走](/entries/caa#cantonese-茶走)
  //
    , caa5
    , [搽~(smudge)](/entries/caa#cantonese-搽-smudge)
  //
    , caa5 wo5
    , [搽禍](/entries/caa#cantonese-搽禍)
  //
    , caai1
    , [差](/entries/caai#cantonese-差)
  //
    , caai1 bo1
    , [搋波](/entries/caai#cantonese-搋波)
  //
    , caai1 cing4 cam4
    , [猜呈沉](/entries/cing#cantonese-猜呈沉)
  //
    , caam5
    , [鏨](/entries/caam#cantonese-鏨)
  //
    , caan2
    , [剷](/entries/caan#cantonese-剷)
  //
    , caang1
    , [鐺](/entries/caang#cantonese-鐺)
  //
    , caang3
    , [{𨅝=⿰𧾷牚}](/entries/caang#cantonese-𨅝)
  //
    , caang3 toi4-2 goek3
    , [{𨅝=⿰𧾷牚}檯腳](/entries/caang#cantonese-𨅝檯腳)
  //
    , caang4
    , [{𥋇=⿰目掌}](/entries/caang#cantonese-𥋇)
  //
    , caang4 ngaan5
    , [{𥋇=⿰目掌}眼](/entries/caang#cantonese-𥋇眼)
  //
    , caap3
    , [插](/entries/caap#cantonese-插)
  //
    , caap3 zong1 gaa3 wo6
    , [插贓嫁禍](/entries/caap#cantonese-插贓嫁禍)
  //
    , caat3 gaau1
    , [擦膠](/entries/caat#cantonese-擦膠)
  //
    , caat3 haai4
    , [擦鞋](/entries/caat#cantonese-擦鞋)
  //
    , caat3 zi2 gaau1
    , [擦紙膠](/entries/caat#cantonese-擦紙膠)
  //
    , caau2
    , [炒](/entries/caau#cantonese-炒)
  //
    , caau2 jau4 jyu4-2
    , [炒魷魚](/entries/caau#cantonese-炒魷魚)
  //
    , caau2 jau4-2
    , [炒魷](/entries/caau#cantonese-炒魷)
  //
    , caau3
    , [摷](/entries/caau#cantonese-摷)
  //
    , caau4
    , [巢](/entries/caau#cantonese-巢)
  //
    , caau4 mang1 mang1
    , [巢{𠵼=⿰口孟}{𠵼=⿰口孟}](/entries/caau#cantonese-巢𠵼𠵼)
  //
    , caau4 mang1 mang3
    , [巢{𠵼=⿰口孟}{𠵼=⿰口孟}](/entries/caau#cantonese-巢𠵼𠵼)
  //
    , cai4 cap1 cap1
    , [齊戢戢](/entries/cap#cantonese-齊戢戢)
  //
    , cam1
    , [侵](/entries/cam#cantonese-侵)
  //
    , cam3
    , [讖](/entries/cam#cantonese-讖)
  //
    , cam4 jat6
    , [尋日](/entries/cam#cantonese-尋日)
  //
    , can1
    , [嚫](/entries/can#cantonese-嚫)
  //
    , can3
    , [襯](/entries/can#cantonese-襯)
  //
    , cat6
    , [{𨳍=⿵門七}](/entries/cat#cantonese-𨳍)
  //
    , cau1
    , [抽](/entries/cau#cantonese-抽)
  //
    , cau1 cing3
    , [抽秤](/entries/cing#cantonese-抽秤)
  //
    , cau1 hei3 sin3
    , [抽氣扇](/entries/cau#cantonese-抽氣扇)
  //
    , cau2 joeng6-2
    , [醜樣](/entries/cau#cantonese-醜樣)
  //
    , cau3
    , [湊](/entries/cau#cantonese-湊)
  //
    , cau4-2
    , [籌](/entries/cau#cantonese-籌)
  //
    , ce1
    , [唓](/entries/ce#cantonese-唓)
  //
    , ce2
    , [扯](/entries/ce#cantonese-扯)
  //
    , ce3 lou6-2
    , [斜路](/entries/ce#cantonese-斜路)
  //
    , ce5
    , [唓](/entries/ce#cantonese-唓)
  //
    , cek3
    , [{𤷫=⿸疒刺}](/entries/cek#cantonese-𤷫)
  //
    , ceng1
    , [青](/entries/cing#cantonese-青)
  //
    , ceng1 bi1 bi1
    , [青啤啤](/entries/cing#cantonese-青啤啤)
  //
    , ceng1 dau6-2
    , [青豆](/entries/cing#cantonese-青豆)
  //
    , ceng1 gwaa1
    , [青瓜](/entries/cing#cantonese-青瓜)
  //
    , ceng1 ning4-2
    , [青檸](/entries/cing#cantonese-青檸)
  //
    , ceoi1
    , [吹](/entries/ceoi#cantonese-吹)
  //
    , ceoi1 seoi2
    , [吹水](/entries/ceoi#cantonese-吹水)
  //
    , ceoi1 zoeng3
    , [吹脹](/entries/ceoi#cantonese-吹脹)
  //
    , ceoi3 bok1 bok1
    , [脆扑扑](/entries/ceoi#cantonese-脆扑扑)
  //
    , ceoi3 ceoi3-2 dei6-2
    , [趣趣地](/entries/ceoi#cantonese-趣趣地)
  //
    , ceoi4
    , [錘](/entries/ceoi#cantonese-錘)
  //
    , ceoi4
    , [除](/entries/ceoi#cantonese-除)
  //
    , ceoi4
    , [{𡃴=⿰口隨}](/entries/ceoi#cantonese-𡃴)
  //
    , ceoi4 zai2
    , [錘仔](/entries/ceoi#cantonese-錘仔)
  //
    , ceon1
    , [膥](/entries/ceon#cantonese-膥)
  //
    , ceot1
    , [出](/entries/ceot#cantonese-出)
  //
    , ci1
    , [黐](/entries/ci#cantonese-黐)
  //
    , ci1 fai3
    , [黐肺](/entries/ci#cantonese-黐肺)
  //
    , ci1 lei6 gan1
    , [黐脷根](/entries/ci#cantonese-黐脷根)
  //
    , ci1 maa1 gan1
    , [黐孖筋](/entries/ci#cantonese-黐孖筋)
  //
    , ci1 sin3
    , [黐線](/entries/ci#cantonese-黐線)
  //
    , ci5
    , [似](/entries/ci#cantonese-似)
  //
    , ci5 joeng6-2
    , [似樣](/entries/ci#cantonese-似樣)
  //
    , cik1
    , [摵](/entries/cik#cantonese-摵)
  //
    , cik1
    , [{𥄎=⿱目攴}](/entries/cik#cantonese-𥄎)
  //
    , cim1
    , [㔐](/entries/cim#cantonese-㔐)
  //
    , cim3 gin3
    , [僭建](/entries/cim#cantonese-僭建)
  //
    , cim4
    , [撍](/entries/cim#cantonese-撍)
  //
    , cim5 gin3
    , [僭建](/entries/cim#cantonese-僭建)
  //
    , cin1 cau1
    , [韆鞦](/entries/cin#cantonese-韆鞦)
  //
    , cin4-2 ngan4-2
    , [錢銀](/entries/cin#cantonese-錢銀)
  //
    , cing4-1 cam4-1 mo4 gaau3 caa1 siu1 baau1
    , [呈沉磨鉸叉燒包](/entries/cing#cantonese-呈沉磨鉸叉燒包)
  //
    , cit3
    , [切](/entries/cit#cantonese-切)
  //
    , cit3 gai1
    , [切雞](/entries/cit#cantonese-切雞)
  //
    , ciu1
    , [超](/entries/ciu#cantonese-超)
  //
    , co1 co1
    , [初初](/entries/co#cantonese-初初)
  //
    , co1 go1
    , [初哥](/entries/co#cantonese-初哥)
  //
    , co4 daai6 di2
    , [鋤大弟](/entries/co#cantonese-鋤大弟)
  //
    , co4 di2
    , [鋤弟](/entries/co#cantonese-鋤弟)
  //
    , co5
    , [坐](/entries/zo#cantonese-坐)
  //
    , co5 dai1
    , [坐低](/entries/zo#cantonese-坐低)
  //
    , co5 wan2 gei1
    , [坐穩機](/entries/zo#cantonese-坐穩機)
  //
    , coek3
    , [灼](/entries/coek#cantonese-灼)
  //
    , coeng3
    , [暢](/entries/coeng#cantonese-暢)
  //
    , coeng4 hei3
    , [長氣](/entries/coeng#cantonese-長氣)
  //
    , coeng4 meng6 ce3
    , [長命斜](/entries/ce#cantonese-長命斜)
  //
    , coeng4-2
    , [腸](/entries/coeng#cantonese-腸)
  //
    , coeng4-2 fan2
    , [腸粉](/entries/coeng#cantonese-腸粉)
  //
    , coi1
    , [啋](/entries/coi#cantonese-啋)
  //
    , coi2 sou3
    , [彩數](/entries/coi#cantonese-彩數)
  //
    , coi3
    , [菜](/entries/coi#cantonese-菜)
  //
    , cok3
    , [剒](/entries/cok#cantonese-剒)
  //
    , cou2 faa1 tau4-2
    , [草花頭](/entries/cou#cantonese-草花頭)
  //
    , cou5
    , [造](/entries/cou#cantonese-造)
  //
    , cung1
    , [衝](/entries/cung#cantonese-衝)
  //
    , cyu3
    , [處](/entries/cyu#cantonese-處)
  //
    , cyun1 bou1
    , [穿煲](/entries/cyun#cantonese-穿煲)
  //
    , cyun1 lung4-1
    , [穿窿](/entries/cyun#cantonese-穿窿)
  //
    , cyun3
    , [串](/entries/cyun#cantonese-串)
  //
    , daa2 fu2 tau4
    , [打斧頭](/entries/fu#cantonese-打斧頭)
  //
    , daa2 haam3 lou6
    , [打喊露](/entries/haam#cantonese-打喊露)
  //
    , daa2 laang5 zan3
    , [打冷震](/entries/zan#cantonese-打冷震)
  //
    , daa2 zim1
    , [打尖](/entries/zim#cantonese-打尖)
  //
    , daai6 ban6 zoeng6
    , [大笨象](/entries/zoeng#cantonese-大笨象)
  //
    , daai6 zan6 zoeng6
    , [大陣仗](/entries/zoeng#cantonese-大陣仗)
  //
    , dak1 cik1
    , [得敕](/entries/cik#cantonese-得敕)
  //
    , dak1 zai6
    , [得嚌](/entries/zai#cantonese-得嚌)
  //
    , diu3-4 diu3-2 fing6
    , [吊吊揈](/entries/fing#cantonese-吊吊揈)
  //
    , e6
    , [㖡](/entries/e#cantonese-㖡)
  //
    , faa1
    , [花](/entries/faa#cantonese-花)
  //
    , faa1 maa5
    , [花碼](/entries/faa#cantonese-花碼)
  //
    , faa1 min6 maau1
    , [花面貓](/entries/faa#cantonese-花面貓)
  //
    , faa1 zi2
    , [花紙](/entries/zi#cantonese-花紙)
  //
    , faai3 ceoi3
    , [快脆](/entries/faai#cantonese-快脆)
  //
    , faai3 leng3 zeng3
    , [快靚正](/entries/zing#cantonese-快靚正)
  //
    , faak3
    , [{𢫦=⿰扌百}](/entries/faak#cantonese-𢫦)
  //
    , faan1
    , [反](/entries/faan#cantonese-反)
  //
    , faan1
    , [返](/entries/faan#cantonese-返)
  //
    , faan1 zi2
    , [番子](/entries/faan#cantonese-番子)
  //
    , faan1 zyun3 tau4
    , [返轉頭](/entries/faan#cantonese-返轉頭)
  //
    , fai1 ceon1
    , [揮春](/entries/fai#cantonese-揮春)
  //
    , fai3 si6
    , [費事](/entries/fai#cantonese-費事)
  //
    , fak6
    , [掝](/entries/fik#cantonese-掝)
  //
    , fan1 fan1 zung1
    , [分分鐘](/entries/fan#cantonese-分分鐘)
  //
    , fan3
    , [瞓](/entries/fan#cantonese-瞓)
  //
    , fan3 gaau3
    , [瞓覺](/entries/fan#cantonese-瞓覺)
  //
    , fan3 san1
    , [瞓身](/entries/fan#cantonese-瞓身)
  //
    , fan3 zoek6
    , [瞓着](/entries/fan#cantonese-瞓着)
  //
    , fan6 hei3
    , [忿氣](/entries/fan#cantonese-忿氣)
  //
    , fan6-2
    , [份](/entries/fan#cantonese-份)
  //
    , fang4
    , [揈~(hit)](/entries/fang#cantonese-揈-hit)
  //
    , fang4
    , [訇](/entries/fang#cantonese-訇)
  //
    , fang6
    , [揈~(hit)](/entries/fang#cantonese-揈-hit)
  //
    , fang6
    , [揈~(swing)](/entries/fing#cantonese-揈-swing)
  //
    , fat1
    , [唿](/entries/fat#cantonese-唿)
  //
    , fe1
    , [啡](/entries/fe#cantonese-啡)
  //
    , fe1 sik1
    , [啡色](/entries/fe#cantonese-啡色)
  //
    , fe4
    , [淝](/entries/fe#cantonese-淝)
  //
    , fe4 fe4-2
    , [淝淝](/entries/fe#cantonese-淝淝)
  //
    , fe6
    , [淝](/entries/fe#cantonese-淝)
  //
    , fei1
    , [飛](/entries/fei#cantonese-飛)
  //
    , fei1 hei2
    , [飛起](/entries/fei#cantonese-飛起)
  //
    , fei4 dat1 dat1
    , [肥腯腯](/entries/fei#cantonese-肥腯腯)
  //
    , fei4 dyut1 dyut1
    , [肥嘟嘟](/entries/fei#cantonese-肥嘟嘟)
  //
    , fei4 tan4 tan4
    , [肥揗揗](/entries/fei#cantonese-肥揗揗)
  //
    , fik6
    , [掝](/entries/fik#cantonese-掝)
  //
    , fing6
    , [揈~(swing)](/entries/fing#cantonese-揈-swing)
  //
    , fing6 tau4 jyun4-2
    , [揈頭丸](/entries/fing#cantonese-揈頭丸)
  //
    , fo2
    , [火](/entries/fo#cantonese-火)
  //
    , fo2 gei3
    , [伙記](/entries/fo#cantonese-伙記)
  //
    , fo2 zuk1
    , [火燭](/entries/zuk#cantonese-火燭)
  //
    , fo2 zuk1 ce1
    , [火燭車](/entries/zuk#cantonese-火燭車)
  //
    , fong1 sei2
    , [慌死](/entries/fong#cantonese-慌死)
  //
    , fu1 lou2
    , [夫佬](/entries/fu#cantonese-夫佬)
  //
    , fu2 tau4-2 bin1
    , [斧頭邊](/entries/fu#cantonese-斧頭邊)
  //
    , fung6
    , [鳳](/entries/fung#cantonese-鳳)
  //
    , fung6 zaau2
    , [鳳爪](/entries/fung#cantonese-鳳爪)
  //
    , fung6-2
    , [鳳](/entries/fung#cantonese-鳳)
  //
    , gaa1 fo2
    , [家伙](/entries/fo#cantonese-家伙)
  //
    , gaa1 fo2-1
    , [家伙](/entries/fo#cantonese-家伙)
  //
    , gaa1 ze2-1
    , [家姐](/entries/ze#cantonese-家姐)
  //
    , gaa3 fe1 sik1
    , [咖啡色](/entries/fe#cantonese-咖啡色)
  //
    , gaai1 zyun1
    , [階磚](/entries/zyun#cantonese-階磚)
  //
    , gaan3 cek3-2
    , [間尺](/entries/cek#cantonese-間尺)
  //
    , gaap3 fan6-2
    , [夾份](/entries/fan#cantonese-夾份)
  //
    , gaat6 zaat6
    , [曱甴](/entries/zaat#cantonese-曱甴)
  //
    , gaat6 zaat6-2
    , [曱甴](/entries/zaat#cantonese-曱甴)
  //
    , gaau1 zi2
    , [膠紙](/entries/zi#cantonese-膠紙)
  //
    , gaau3 zin2
    , [鉸剪](/entries/zin#cantonese-鉸剪)
  //
    , gai1 pei4 zi2
    , [雞皮紙](/entries/zi#cantonese-雞皮紙)
  //
    , gam2
    , [噉](/entries/gam#cantonese-噉)
  //
    , gam2
    , [錦](/entries/gam#cantonese-錦)
  //
    , gam3
    , [咁](/entries/gam#cantonese-咁)
  //
    , gam3 soeng6 haa6-2
    , [咁上下](/entries/gam#cantonese-咁上下)
  //
    , gam3 zai6
    , [咁嚌](/entries/zai#cantonese-咁嚌)
  //
    , gau2 zaau2 bin1
    , [狗爪邊](/entries/zaau#cantonese-狗爪邊)
  //
    , gau2 zaau2 tau4
    , [狗爪頭](/entries/zaau#cantonese-狗爪頭)
  //
    , goek3 zi2 gung1
    , [腳趾公](/entries/zi#cantonese-腳趾公)
  //
    , goek3 zi2 mei5-1
    , [腳趾尾](/entries/zi#cantonese-腳趾尾)
  //
    , gwit1
    , [{𠵯=⿰口刮}](/entries/gwit#cantonese-𠵯)
  //
    , haa1
    , [㗇](/entries/haa#cantonese-㗇)
  //
    , haa1
    , [蝦](/entries/haa#cantonese-蝦)
  //
    , haa2
    , [吓~(interrogative)](/entries/haa#cantonese-吓-interrogative)
  //
    , haa5
    , [吓~(modifier)](/entries/haa#cantonese-吓-modifier)
  //
    , haa5
    , [吓~(during)](/entries/haa#cantonese-吓-during)
  //
    , haa5-2
    , [吓~(during)](/entries/haa#cantonese-吓-during)
  //
    , haai1
    , [揩](/entries/haai#cantonese-揩)
  //
    , haai4
    , [嚡~(interjection)](/entries/haai#cantonese-嚡-interjection)
  //
    , haai4
    , [嚡~(rough)](/entries/haai#cantonese-嚡-rough)
  //
    , haai4 saap3 saap3
    , [嚡澀澀](/entries/haai#cantonese-嚡澀澀)
  //
    , haai4 saap6 saap6
    , [嚡澀澀](/entries/haai#cantonese-嚡澀澀)
  //
    , haai5
    , [嚡~(interjection)](/entries/haai#cantonese-嚡-interjection)
  //
    , haak6
    , [喀](/entries/haak#cantonese-喀)
  //
    , haam3
    , [喊](/entries/haam#cantonese-喊)
  //
    , haam4
    , [鹹](/entries/haam#cantonese-鹹)
  //
    , haam4 fung1 nin4
    , [咸豐年](/entries/haam#cantonese-咸豐年)
  //
    , haam4 sap1
    , [鹹濕](/entries/haam#cantonese-鹹濕)
  //
    , haan1
    , [慳](/entries/haan#cantonese-慳)
  //
    , haan4 haan4-2 dei6-2
    , [閒閒地](/entries/haan#cantonese-閒閒地)
  //
    , haang4
    , [行~(walk)](/entries/hang#cantonese-行-walk)
  //
    , haang4 gaai1
    , [行街](/entries/hang#cantonese-行街)
  //
    , haang4 haang4 kei5 kei5
    , [行行企企](/entries/hang#cantonese-行行企企)
  //
    , haang4 lou6
    , [行路](/entries/hang#cantonese-行路)
  //
    , haap3 cou3
    , [呷醋](/entries/cou#cantonese-呷醋)
  //
    , hai1
    , [閪](/entries/hai#cantonese-閪)
  //
    , hai2
    , [喺](/entries/hai#cantonese-喺)
  //
    , hai2 dou6
    , [喺度](/entries/hai#cantonese-喺度)
  //
    , hai6
    , [係](/entries/hai#cantonese-係)
  //
    , hai6 dou1
    , [係都](/entries/hai#cantonese-係都)
  //
    , hai6 gam2
    , [係噉](/entries/hai#cantonese-係噉)
  //
    , hai6 gam2 ji3-2
    , [係噉意](/entries/gam#cantonese-係噉意)
  //
    , hai6 gam2 sin1
    , [係噉先](/entries/gam#cantonese-係噉先)
  //
    , hai6 mai6
    , [係咪](/entries/hai#cantonese-係咪)
  //
    , hak1 maa4-1 maa4-1
    , [黑麻麻](/entries/hak#cantonese-黑麻麻)
  //
    , hak1 mang1 mang1
    , [黑{𠵼=⿰口孟}{𠵼=⿰口孟}](/entries/hak#cantonese-黑𠵼𠵼)
  //
    , hak1 mi1 mang1
    , [黑咪{𠵼=⿰口孟}](/entries/hak#cantonese-黑咪𠵼)
  //
    , hak1 si2 lak6 gwak6
    , [黑屎竻掘](/entries/hak#cantonese-黑屎竻掘)
  //
    , ham6 gaa1 caan2
    , [冚家剷](/entries/caan#cantonese-冚家剷)
  //
    , han4
    , [痕](/entries/han#cantonese-痕)
  //
    , han6
    , [恨](/entries/han#cantonese-恨)
  //
    , hang4
    , [行~(taut)](/entries/hang#cantonese-行-taut)
  //
    , hat1 jan4 zang1
    , [乞人憎](/entries/zang#cantonese-乞人憎)
  //
    , hau6 mei5 zam2
    , [後尾枕](/entries/zam#cantonese-後尾枕)
  //
    , he3
    , [{𠺪=⿰口氣}](/entries/he#cantonese-𠺪)
  //
    , hoi1 fo2 cyun3
    , [開火爨](/entries/cyun#cantonese-開火爨)
  //
    , hou2 coi2
    , [好彩](/entries/coi#cantonese-好彩)
  //
    , jaang3
    , [{𨅝=⿰𧾷牚}](/entries/caang#cantonese-𨅝)
  //
    , jaang3 toi4-2 goek3
    , [{𨅝=⿰𧾷牚}檯腳](/entries/caang#cantonese-𨅝檯腳)
  //
    , jat1 cau1 ji6 nang3
    , [一抽二褦](/entries/cau#cantonese-一抽二褦)
  //
    , jat1 zan6
    , [一陣~(moment)](/entries/zan#cantonese-一陣-moment)
  //
    , jat1 zan6
    , [一陣~(later)](/entries/zan#cantonese-一陣-later)
  //
    , jat1 zan6 gaan1
    , [一陣間](/entries/zan#cantonese-一陣間)
  //
    , jat1 zan6-2
    , [一陣~(later)](/entries/zan#cantonese-一陣-later)
  //
    , jat1 zou2
    , [一早](/entries/zou#cantonese-一早)
  //
    , jau5 zaau2
    , [有找](/entries/zaau#cantonese-有找)
  //
    , jau5 zan6 si4
    , [有陣時](/entries/zan#cantonese-有陣時)
  //
    , jau5 zan6 si4-2
    , [有陣時](/entries/zan#cantonese-有陣時)
  //
    , ji5 cin4
    , [以前](/entries/cin#cantonese-以前)
  //
    , jin1 caan2
    , [煙鏟](/entries/caan#cantonese-煙鏟)
  //
    , jing6-2 zan1
    , [認真](/entries/zan#cantonese-認真)
  //
    , jit6 fai3-2
    , [熱痱](/entries/fai#cantonese-熱痱)
  //
    , kwaak1
    , [{𡃈=⿰口緙}](/entries/kwaak#cantonese-𡃈)
  //
    , kwang3
    , [纊](/entries/kwang#cantonese-纊)
  //
    , laa5 zaa2
    , [揦鮓](/entries/zaa#cantonese-揦鮓)
  //
    , laap6 zaap6
    , [垃雜](/entries/zaap#cantonese-垃雜)
  //
    , lai4-2 zan1
    , [嚟真](/entries/zan#cantonese-嚟真)
  //
    , lak1 kak1
    , [肋揢](/entries/kak#cantonese-肋揢)
  //
    , loeng5 fan6-2
    , [兩份](/entries/fan#cantonese-兩份)
  //
    , lou5 can3
    , [老襯](/entries/can#cantonese-老襯)
  //
    , lou5 cau1
    , [老抽](/entries/cau#cantonese-老抽)
  //
    , lou5 cin1
    , [老千](/entries/cin#cantonese-老千)
  //
    , lou5 zok3
    , [老作](/entries/zok#cantonese-老作)
  //
    , m4 co3
    , [唔錯](/entries/co#cantonese-唔錯)
  //
    , m4 fong1
    , [唔慌](/entries/fong#cantonese-唔慌)
  //
    , m4 fong1 m4
    , [唔慌唔](/entries/fong#cantonese-唔慌唔)
  //
    , m4 seon3 ce4-2
    , [唔信邪](/entries/ce#cantonese-唔信邪)
  //
    , maa1 fan6-2
    , [孖份](/entries/fan#cantonese-孖份)
  //
    , maa4 zoek3
    , [麻雀](/entries/zoek#cantonese-麻雀)
  //
    , maa4 zoek3-2
    , [麻雀](/entries/zoek#cantonese-麻雀)
  //
    , man1 dou1 fan3
    , [蚊都瞓](/entries/fan#cantonese-蚊都瞓)
  //
    , man1 fan3
    , [蚊瞓](/entries/fan#cantonese-蚊瞓)
  //
    , mat1 zai6
    , [乜嚌](/entries/zai#cantonese-乜嚌)
  //
    , mei5-1 zi2
    , [尾指](/entries/zi#cantonese-尾指)
  //
    , min6 ceng1
    , [面青](/entries/cing#cantonese-面青)
  //
    , min6 zyu1
    , [面珠](/entries/zyu#cantonese-面珠)
  //
    , min6 zyu1 dan1
    , [面珠墩](/entries/zyu#cantonese-面珠墩)
  //
    , mou5 co3
    , [冇錯](/entries/co#cantonese-冇錯)
  //
    , mun4 caam5
    , [門棖](/entries/caam#cantonese-門棖)
  //
    , ngaak1
    , [呃](/entries/aak#cantonese-呃)
  //
    , ngaan5 fan3
    , [眼瞓](/entries/fan#cantonese-眼瞓)
  //
    , no6 mai5 ci4
    , [糯米糍](/entries/ci#cantonese-糯米糍)
  //
    , paa3 cau2
    , [怕醜](/entries/cau#cantonese-怕醜)
  //
    , peng4 leng3 zeng3
    , [平靚正](/entries/zing#cantonese-平靚正)
  //
    , pou4 min6-2
    , [浮面](/entries/fau#cantonese-浮面)
  //
    , pou4 tau4
    , [浮頭](/entries/fau#cantonese-浮頭)
  //
    , puk1 gaai1
    , [仆街](/entries/puk#cantonese-仆街)
  //
    , puk1 zik6
    , [仆直](/entries/puk#cantonese-仆直)
  //
    , saa1 can4
    , [沙塵](/entries/can#cantonese-沙塵)
  //
    , saam1 man4 zi6
    , [三文治](/entries/zi#cantonese-三文治)
  //
    , saang1 cau1
    , [生抽](/entries/cau#cantonese-生抽)
  //
    , sai1 ce4
    , [西斜](/entries/ce#cantonese-西斜)
  //
    , sai3 ze2
    , [細姐](/entries/ze#cantonese-細姐)
  //
    , san1 pou5
    , [新婦](/entries/fu#cantonese-新婦)
  //
    , san4 zou2
    , [晨早](/entries/zou#cantonese-晨早)
  //
    , sau2 zi2 gung1
    , [手指公](/entries/zi#cantonese-手指公)
  //
    , sau2 zi2 mei5-1
    , [手指尾](/entries/zi#cantonese-手指尾)
  //
    , sek6 ceon1
    , [石膥](/entries/ceon#cantonese-石膥)
  //
    , si2 fat1
    , [屎窟](/entries/fat#cantonese-屎窟)
  //
    , si3 zeng3
    , [四正](/entries/zing#cantonese-四正)
  //
    , sik6 zi2
    , [食指](/entries/zi#cantonese-食指)
  //
    , syu3
    , [處](/entries/cyu#cantonese-處)
  //
    , waa6 zaai1
    , [話齋](/entries/zaai#cantonese-話齋)
  //
    , za1 maa3
    , [之嘛](/entries/zaa#cantonese-之嘛)
  //
    , za3
    , [咋](/entries/zaa#cantonese-咋)
  //
    , za4
    , [喳](/entries/zaa#cantonese-喳)
  //
    , zaa1
    , [揸](/entries/zaa#cantonese-揸)
  //
    , zaa1
    , [渣](/entries/zaa#cantonese-渣)
  //
    , zaa2
    , [鮓](/entries/zaa#cantonese-鮓)
  //
    , zaa3
    , [咋](/entries/zaa#cantonese-咋)
  //
    , zaa3 dai3
    , [詐諦](/entries/zaa#cantonese-詐諦)
  //
    , zaa4
    , [喳](/entries/zaa#cantonese-喳)
  //
    , zaa6
    , [拃](/entries/zaa#cantonese-拃)
  //
    , zaai1
    , [齋](/entries/zaai#cantonese-齋)
  //
    , zaak3
    , [矺](/entries/zaak#cantonese-矺)
  //
    , zaak6
    , [矺](/entries/zaak#cantonese-矺)
  //
    , zaam2
    , [䁪](/entries/zaam#cantonese-䁪)
  //
    , zaan2
    , [㜺](/entries/zaan#cantonese-㜺)
  //
    , zaan2
    , [盞](/entries/zaan#cantonese-盞)
  //
    , zaan2 gwai2
    , [㜺鬼](/entries/zaan#cantonese-㜺鬼)
  //
    , zaang1
    , [㬹](/entries/zaang#cantonese-㬹)
  //
    , zaang1
    , [爭](/entries/zang#cantonese-爭)
  //
    , zaang1 zoi6
    , [爭在](/entries/zang#cantonese-爭在)
  //
    , zaang6
    , [掙](/entries/zaang#cantonese-掙)
  //
    , zaap6
    , [鈒~(noun)](/entries/zaap#cantonese-鈒-noun)
  //
    , zaap6
    , [鈒~(verb)](/entries/zaap#cantonese-鈒-verb)
  //
    , zaap6
    , [雜](/entries/zaap#cantonese-雜)
  //
    , zaap6 ba1 lang1
    , [雜崩冷](/entries/zaap#cantonese-雜崩冷)
  //
    , zaap6 baa1 laang1
    , [雜崩冷](/entries/zaap#cantonese-雜崩冷)
  //
    , zaap6 bang1 lang1
    , [雜崩冷](/entries/zaap#cantonese-雜崩冷)
  //
    , zaap6-2
    , [鈒~(noun)](/entries/zaap#cantonese-鈒-noun)
  //
    , zaat3 maa5
    , [紮馬](/entries/zaat#cantonese-紮馬)
  //
    , zaat3 seng2
    , [扎醒](/entries/zaat#cantonese-扎醒)
  //
    , zaat3 zaat3 tiu3
    , [扎扎跳](/entries/zaat#cantonese-扎扎跳)
  //
    , zaau2 sou3
    , [找數](/entries/zaau#cantonese-找數)
  //
    , zai1
    , [擠](/entries/zai#cantonese-擠)
  //
    , zai1 bik1
    , [擠迫](/entries/zai#cantonese-擠迫)
  //
    , zai2
    , [仔](/entries/zai#cantonese-仔)
  //
    , zai3
    , [制](/entries/zai#cantonese-制)
  //
    , zai3
    , [掣](/entries/zai#cantonese-掣)
  //
    , zai6
    , [滯](/entries/zai#cantonese-滯)
  //
    , zam1 baan2
    , [砧板](/entries/zam#cantonese-砧板)
  //
    , zam1 caa4 dai6 seoi2
    , [斟茶遞水](/entries/zam#cantonese-斟茶遞水)
  //
    , zam2 zyu6
    , [枕住](/entries/zam#cantonese-枕住)
  //
    , zam3
    , [浸](/entries/zam#cantonese-浸)
  //
    , zam6
    , [{𠹻=⿰口朕}](/entries/zam#cantonese-𠹻)
  //
    , zan6
    , [陣~(moment)](/entries/zan#cantonese-陣-moment)
  //
    , zan6
    , [陣~(time)](/entries/zan#cantonese-陣-time)
  //
    , zan6 gaan1
    , [陣間](/entries/zan#cantonese-陣間)
  //
    , zan6-2
    , [陣~(time)](/entries/zan#cantonese-陣-time)
  //
    , zap1
    , [執](/entries/zap#cantonese-執)
  //
    , zap1
    , [蓻](/entries/zap#cantonese-蓻)
  //
    , zap1 co3 zi6 nap1
    , [執錯字粒](/entries/zap#cantonese-執錯字粒)
  //
    , zap1 gwat1
    , [執骨](/entries/zap#cantonese-執骨)
  //
    , zap1 lap1
    , [執笠](/entries/zap#cantonese-執笠)
  //
    , zap1 maa1
    , [執媽](/entries/zap#cantonese-執媽)
  //
    , zap1 maa5
    , [執碼~(verb)](/entries/zap#cantonese-執碼-verb)
  //
    , zap1 maa5-2
    , [執碼~(noun)](/entries/zap#cantonese-執碼-noun)
  //
    , zap1 saang1
    , [執生](/entries/zap#cantonese-執生)
  //
    , zap1 syu1
    , [執輸](/entries/zap#cantonese-執輸)
  //
    , zap1 zai2
    , [執仔](/entries/zap#cantonese-執仔)
  //
    , zap1 zai2 po4-2
    , [執仔婆](/entries/zap#cantonese-執仔婆)
  //
    , zat1
    , [枳](/entries/zat#cantonese-枳)
  //
    , zat1
    , [質](/entries/zat#cantonese-質)
  //
    , zat6
    , [窒](/entries/zat#cantonese-窒)
  //
    , zat6 pou5
    , [姪婦](/entries/zat#cantonese-姪婦)
  //
    , zat6 zai2
    , [姪仔](/entries/zat#cantonese-姪仔)
  //
    , zau1
    , [揪](/entries/zau#cantonese-揪)
  //
    , zau1 san1 dou1 mou5 zoeng1 lei6
    , [周身刀冇張利](/entries/zau#cantonese-周身刀冇張利)
  //
    , zau1 si4
    , [周時](/entries/zau#cantonese-周時)
  //
    , zau2
    , [走](/entries/zau#cantonese-走)
  //
    , zau2 gai1
    , [走雞](/entries/zau#cantonese-走雞)
  //
    , zau2 heoi3
    , [走去](/entries/zau#cantonese-走去)
  //
    , zau2 jau4-2
    , [走油](/entries/zau#cantonese-走油)
  //
    , zau2 lat1
    , [走甩](/entries/zau#cantonese-走甩)
  //
    , zau2 lou6-2
    , [走路](/entries/zau#cantonese-走路)
  //
    , zau2 zaan2
    , [走趲](/entries/zaan#cantonese-走趲)
  //
    , zau6
    , [就](/entries/zau#cantonese-就)
  //
    , zau6 faai3
    , [就快](/entries/zau#cantonese-就快)
  //
    , zau6 gam2
    , [就噉](/entries/gam#cantonese-就噉)
  //
    , zau6 lai4
    , [就嚟](/entries/zau#cantonese-就嚟)
  //
    , ze1
    , [啫](/entries/ze#cantonese-啫)
  //
    , ze1
    , [遮](/entries/ze#cantonese-遮)
  //
    , ze1 lei2
    , [啫喱](/entries/ze#cantonese-啫喱)
  //
    , ze1 ze1
    , [啫啫](/entries/ze#cantonese-啫啫)
  //
    , ze4
    , [謝](/entries/ze#cantonese-謝)
  //
    , ze6
    , [謝](/entries/ze#cantonese-謝)
  //
    , zek1
    , [唧](/entries/zek#cantonese-唧)
  //
    , zek3 cau1
    , [隻抽](/entries/cau#cantonese-隻抽)
  //
    , zem1
    , [占](/entries/zim#cantonese-占)
  //
    , zeng3
    , [正](/entries/zing#cantonese-正)
  //
    , zeoi6 sau2
    , [墜手](/entries/zeoi#cantonese-墜手)
  //
    , zeon1
    , [樽](/entries/zeon#cantonese-樽)
  //
    , zeon6 dei6-2
    , [盡地](/entries/zeon#cantonese-盡地)
  //
    , zeot1
    , [捽](/entries/zeot#cantonese-捽)
  //
    , zeot1 zi1
    , [卒之](/entries/zeot#cantonese-卒之)
  //
    , zeu1
    , [焦](/entries/ziu#cantonese-焦)
  //
    , zeu6
    , [噍](/entries/ziu#cantonese-噍)
  //
    , zi1
    , [螆](/entries/zi#cantonese-螆)
  //
    , zi1 cin4
    , [之前](/entries/cin#cantonese-之前)
  //
    , zi1 si6-2
    , [芝士](/entries/zi#cantonese-芝士)
  //
    , zi2
    , [紙](/entries/zi#cantonese-紙)
  //
    , zi2 ji5
    , [指擬](/entries/zi#cantonese-指擬)
  //
    , zi3
    , [至](/entries/zi#cantonese-至)
  //
    , zi3 zoi6
    , [志在](/entries/zi#cantonese-志在)
  //
    , zi6
    , [字](/entries/zi#cantonese-字)
  //
    , zi6
    , [治](/entries/zi#cantonese-治)
  //
    , zik1
    , [則](/entries/zik#cantonese-則)
  //
    , zik1
    , [唧](/entries/zik#cantonese-唧)
  //
    , zik6 cing4
    , [直程](/entries/zik#cantonese-直程)
  //
    , zik6 tau4
    , [直頭](/entries/zik#cantonese-直頭)
  //
    , zim1
    , [占](/entries/zim#cantonese-占)
  //
    , zim1 deoi6-2
    , [尖隊](/entries/zim#cantonese-尖隊)
  //
    , zin3
    , [薦~(noun)](/entries/zin#cantonese-薦-noun)
  //
    , zin3
    , [薦~(verb)](/entries/zin#cantonese-薦-verb)
  //
    , zin3 zeoi2
    , [箭嘴](/entries/zin#cantonese-箭嘴)
  //
    , zin3-2
    , [薦~(noun)](/entries/zin#cantonese-薦-noun)
  //
    , zin6 gaak3
    , [賤格](/entries/zin#cantonese-賤格)
  //
    , zing2
    , [整](/entries/zing#cantonese-整)
  //
    , zing2 gu2
    , [整蠱](/entries/zing#cantonese-整蠱)
  //
    , zing2 sik1 zing2 seoi2
    , [整色整水](/entries/zing#cantonese-整色整水)
  //
    , zing3 waa6
    , [正話](/entries/zing#cantonese-正話)
  //
    , zing6
    , [淨](/entries/zing#cantonese-淨)
  //
    , zing6 gai1 gai1
    , [靜雞雞](/entries/zing#cantonese-靜雞雞)
  //
    , zing6 zing6-2 gai1
    , [靜靜雞](/entries/zing#cantonese-靜靜雞)
  //
    , zip3 maai4
    , [摺埋](/entries/zip#cantonese-摺埋)
  //
    , zit1
    , [擳](/entries/zit#cantonese-擳)
  //
    , zit3
    , [折](/entries/zit#cantonese-折)
  //
    , ziu1
    , [焦](/entries/ziu#cantonese-焦)
  //
    , ziu1 tau4 zou2
    , [朝頭早](/entries/ziu#cantonese-朝頭早)
  //
    , ziu1 zik1
    , [招績](/entries/ziu#cantonese-招績)
  //
    , ziu1 zou2
    , [朝早](/entries/ziu#cantonese-朝早)
  //
    , ziu3 gai3
    , [照計](/entries/ziu#cantonese-照計)
  //
    , ziu6
    , [噍](/entries/ziu#cantonese-噍)
  //
    , zo2
    , [咗](/entries/zo#cantonese-咗)
  //
    , zoe1
    , [脧](/entries/zeoi#cantonese-脧)
  //
    , zoe1 zoe1
    , [啫啫](/entries/ze#cantonese-啫啫)
  //
    , zoek3
    , [着~(wear)](/entries/zoek#cantonese-着-wear)
  //
    , zoek3 guk6
    , [雀局](/entries/zoek#cantonese-雀局)
  //
    , zoek6
    , [着~(on)](/entries/zoek#cantonese-着-on)
  //
    , zoeng1
    , [張](/entries/zoeng#cantonese-張)
  //
    , zoeng6 gan1
    , [橡筋](/entries/zoeng#cantonese-橡筋)
  //
    , zong1
    , [䚎](/entries/zong#cantonese-䚎)
  //
    , zong1 faan6
    , [裝飯](/entries/zong#cantonese-裝飯)
  //
    , zong1 hoeng1
    , [裝香](/entries/zong#cantonese-裝香)
  //
    , zong6 baan2
    , [撞板](/entries/zong#cantonese-撞板)
  //
    , zong6 coi2
    , [撞彩](/entries/zong#cantonese-撞彩)
  //
    , zong6-2 ce4
    , [撞邪](/entries/zong#cantonese-撞邪)
  //
    , zong6-2 gwai2
    , [撞鬼](/entries/zong#cantonese-撞鬼)
  //
    , zou1 zat1
    , [糟質](/entries/zou#cantonese-糟質)
  //
    , zou2 san4
    , [早晨](/entries/zou#cantonese-早晨)
  //
    , zou6
    , [做](/entries/zou#cantonese-做)
  //
    , zou6 dai1
    , [做低](/entries/zou#cantonese-做低)
  //
    , zou6 mat1
    , [做乜](/entries/zou#cantonese-做乜)
  //
    , zou6 mat1 je5
    , [做乜嘢](/entries/zou#cantonese-做乜嘢)
  //
    , zou6 me1
    , [做咩](/entries/zou#cantonese-做咩)
  //
    , zuk1
    , [捉](/entries/zuk#cantonese-捉)
  //
    , zuk1 faa1 tau4-2
    , [竹花頭](/entries/zuk#cantonese-竹花頭)
  //
    , zuk1 ji1 jan4-1
    , [捉伊人](/entries/zuk#cantonese-捉伊人)
  //
    , zuk1 zi6 sat1
    , [捉字蝨](/entries/zuk#cantonese-捉字蝨)
  //
    , zuk6
    , [濁](/entries/zuk#cantonese-濁)
  //
    , zung1
    , [舂](/entries/zung#cantonese-舂)
  //
    , zung1
    , [鐘](/entries/zung#cantonese-鐘)
  //
    , zung1 ji3
    , [中意](/entries/zung#cantonese-中意)
  //
    , zung1 man4-2
    , [中文](/entries/zung#cantonese-中文)
  //
    , zung6
    , [重](/entries/zung#cantonese-重)
  //
    , zyu1 coeng4 fan2
    , [豬腸粉](/entries/coeng#cantonese-豬腸粉)
  //
    , zyu1 gu2-1 lik6-1
    , [朱古力](/entries/zyu#cantonese-朱古力)
  //
    , zyu1 si6
    , [諸事](/entries/zyu#cantonese-諸事)
  //
    , zyu6
    , [住](/entries/zyu#cantonese-住)
  //
    , zyu6
    , [箸](/entries/zyu#cantonese-箸)
  //
    , zyun1 dang1
    , [專登](/entries/zyun#cantonese-專登)
  //
    , zyut3
    , [啜~(suck)](/entries/zyut#cantonese-啜-suck)
  //
    , zyut3
    , [啜~(kiss)](/entries/zyut#cantonese-啜-kiss)
  //
    , zyut3-1
    , [啜~(kiss)](/entries/zyut#cantonese-啜-kiss)
''
||||
<## /terms-table ##>
