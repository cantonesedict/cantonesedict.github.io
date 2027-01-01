#!/usr/bin/env python3

"""
# lint.py

Lint all Conway-Markdown (CMD) source files, with automatic indexing.
"""

import functools
import hashlib
import json
import os
import pickle
import re
import sys
import unicodedata
from collections import defaultdict
from textwrap import indent
from typing import Iterable, Optional, TypeVar

T1 = TypeVar('T1')
T2 = TypeVar('T2')
T3 = TypeVar('T3')

CANTONESE_TONES_CHINESE = ['陰平', '陰上', '陰去', '陽平', '陽上', '陽去', '高陰入', '低陰入', '陽入']
CJK_UNIFIED_IDEOGRAPH_RADICALS = (
    '一丨丶丿乙亅'
    '二亠人儿入八冂冖冫几凵刀力勹匕匚匸十卜卩厂厶又'
    '口囗土士夂夊夕大女子宀寸小尢尸屮山巛工己巾干幺广廴廾弋弓彐彡彳'
    '心戈戶手支攴文斗斤方无日曰月木欠止歹殳毋比毛氏气水火爪父爻爿片牙牛犬'
    '玄玉瓜瓦甘生用田疋疒癶白皮皿目矛矢石示禸禾穴立'
    '竹米糸缶网羊羽老而耒耳聿肉臣自至臼舌舛舟艮色艸虍虫血行衣襾'
    '見角言谷豆豕豸貝赤走足身車辛辰辵邑酉釆里'
    '金長門阜隶隹雨靑非'
    '面革韋韭音頁風飛食首香'
    '馬骨高髟鬥鬯鬲鬼'
    '魚鳥鹵鹿麥麻'
    '黃黍黑黹'
    '黽鼎鼓鼠'
    '鼻齊'
    '齒'
    '龍龜'
    '龠'
)
KANGXI_RADICALS = ''.join(chr(code_point) for code_point in range(0x2F00, 0x2FD6))
TONELESS_JYUTPING_LIST_FROM_WILLIAMS = {
    "'m": ['m'],
    "'ng": ['ng'],
    "(a/)": ['aa'],
    "(a/)i": ['aai'],
    "(a/)k": ['aak'],
    "(a/)m": ['aam'],
    "(a/)n": ['aan'],
    "(a/)ng": ['aang'],
    "(a/)p": ['aap'],
    "(a/)t": ['aat'],
    "(a/)u": ['aau'],
    "(e/)": ['e'],
    "(i/)": ['ji'],
    "(i/)m": ['jim'],
    "(i/)n": ['jin'],
    "(i/)p": ['jip'],
    "(i/)t": ['jit'],
    "(o\\)": ['ou'],
    "(o\\)m": ['am'],
    "(o\\)p": ['ap'],
    "(u/)": ['wu'],
    "(u/)i": ['wui'],
    "(u/)n": ['wun'],
    "(u/)t": ['wut'],
    "(u:)": ['jyu'],
    "(u:)n": ['jyun'],
    "(u:)t": ['jyut'],
    "ai": ['ai'],
    "ak": ['ak'],
    "am": ['am'],
    "ang": ['ang'],
    "ap": ['ap'],
    "at": ['at'],
    "au": ['au'],
    "ch(')(a/)": ['caa'],
    "ch(')(a/)i": ['caai'],
    "ch(')(a/)k": ['caak'],
    "ch(')(a/)m": ['caam'],
    "ch(')(a/)n": ['caan'],
    "ch(')(a/)ng": ['caang'],
    "ch(')(a/)p": ['caap'],
    "ch(')(a/)t": ['caat'],
    "ch(')(a/)u": ['caau'],
    "ch(')(e/)": ['ce'],
    "ch(')(e/)uk": ['coek'],
    "ch(')(e/)ung": ['coeng'],
    "ch(')(i/)": ['ci'],
    "ch(')(i/)m": ['cim'],
    "ch(')(i/)n": ['cin'],
    "ch(')(i/)t": ['cit'],
    "ch(')(u:)": ['ceoi', 'cyu'],
    "ch(')(u:)n": ['cyun'],
    "ch(')ak": ['cak'],
    "ch(')am": ['cam'],
    "ch(')an": ['can'],
    "ch(')ang": ['cang'],
    "ch(')au": ['cau'],
    "ch(')ek": ['cek'],
    "ch(')i(u/)": ['ciu'],
    "ch(')ik": ['cik'],
    "ch(')ing": ['cing'],
    "ch(')o": ['co'],
    "ch(')ok": ['cok'],
    "ch(')ong": ['cong'],
    "ch(')ui": ['ceoi'],
    "ch(')uk": ['cuk'],
    "ch(')un": ['ceon'],
    "ch(')ung": ['cung'],
    "ch(')ut": ['ceot'],
    "ch(a/)": ['zaa'],
    "ch(a/)i": ['zaai'],
    "ch(a/)k": ['zaak'],
    "ch(a/)m": ['zaam'],
    "ch(a/)n": ['zaan'],
    "ch(a/)ng": ['zaang'],
    "ch(a/)p": ['zaap'],
    "ch(a/)t": ['zaat'],
    "ch(a/)u": ['zaau'],
    "ch(e/)": ['ze'],
    "ch(e/)uk": ['zoek'],
    "ch(e/)ung": ['zoeng'],
    "ch(i/)": ['zi'],
    "ch(i/)m": ['zim'],
    "ch(i/)n": ['zin'],
    "ch(i/)p": ['zip'],
    "ch(i/)t": ['zit'],
    "ch(u:)": ['zyu'],
    "ch(u:)n": ['zyun'],
    "ch(u:)t": ['zyut'],
    "ch(u\\)": ['zoe'],
    "chai": ['zai'],
    "chak": ['zak'],
    "cham": ['zam'],
    "chan": ['zan'],
    "chang": ['zang'],
    "chap": ['zap'],
    "chat": ['zat'],
    "chau": ['zau'],
    "chek": ['zek'],
    "cheng": ['zeng'],
    "chi(u/)": ['ziu'],
    "chik": ['zik'],
    "ching": ['zing'],
    "cho": ['zo'],
    "chok": ['zok'],
    "chong": ['zong'],
    "chui": ['zeoi'],
    "chuk": ['zuk'],
    "chun": ['zeon'],
    "chung": ['zung'],
    "chut": ['zeot'],
    "f(a/)": ['faa'],
    "f(a/)i": ['faai'],
    "f(a/)k": ['faak'],
    "f(a/)n": ['faan'],
    "f(a/)t": ['faat'],
    "f(e/)": ['fe'],
    "f(i/)": ['fei'],
    "f(i/)t": ['fit'],
    "f(u/)": ['fu'],
    "f(u/)i": ['fui'],
    "f(u/)n": ['fun'],
    "f(u/)t": ['fut'],
    "fai": ['fai'],
    "fan": ['fan'],
    "fang": ['fang'],
    "fat": ['fat'],
    "fau": ['fau'],
    "fik": ['fik'],
    "fing": ['fing'],
    "fo": ['fo'],
    "fok": ['fok'],
    "fong": ['fong'],
    "fuk": ['fuk'],
    "fung": ['fung'],
    "h(a/)": ['haa'],
    "h(a/)i": ['haai'],
    "h(a/)k": ['haak'],
    "h(a/)m": ['haam'],
    "h(a/)n": ['haan'],
    "h(a/)ng": ['haang'],
    "h(a/)p": ['haap'],
    "h(a/)u": ['haau'],
    "h(e/)": ['he', 'hei'],
    "h(e/)ung": ['hoeng'],
    "h(i/)": ['hei', 'hi'],
    "h(i/)m": ['him'],
    "h(i/)n": ['hin'],
    "h(i/)p": ['hip'],
    "h(i/)t": ['hit'],
    "h(o\\)": ['hou'],
    "h(o\\)m": ['ham'],
    "h(o\\)p": ['hap'],
    "h(u:)": ['heoi'],
    "h(u:)n": ['hyun'],
    "h(u:)t": ['hyut'],
    "h(u\\)": ['hoe'],
    "hai": ['hai'],
    "hak": ['hak'],
    "ham": ['ham'],
    "han": ['han'],
    "hang": ['hang'],
    "hap": ['hap'],
    "hat": ['hat'],
    "hau": ['hau'],
    "hek": ['hek'],
    "heng": ['heng'],
    "hi(u/)": ['hiu'],
    "hing": ['hing'],
    "ho": ['ho'],
    "hoi": ['hoi'],
    "hok": ['hok'],
    "hon": ['hon'],
    "hong": ['hong'],
    "hot": ['hot'],
    "huk": ['huk'],
    "hung": ['hung'],
    "i(u/)": ['jiu'],
    "k(')(a/)": ['kaa'],
    "k(')(a/)i": ['kaai'],
    "k(')(a/)n": ['kaan'],
    "k(')(a/)t": ['kaat'],
    "k(')(a/)u": ['kaau'],
    "k(')(e/)": ['ke'],
    "k(')(e/)uk": ['koek'],
    "k(')(e/)ung": ['koeng'],
    "k(')(i/)": ['kei'],
    "k(')(i/)m": ['kim'],
    "k(')(i/)n": ['kin'],
    "k(')(i/)t": ['kit'],
    "k(')(u/)": ['ku'],
    "k(')(u/)i": ['kui'],
    "k(')(u/)t": ['kut'],
    "k(')(u:)": ['keoi'],
    "k(')(u:)n": ['kyun'],
    "k(')(u:)t": ['kyut'],
    "k(')(u\\)": ['koe'],
    "k(')ai": ['kai'],
    "k(')ak": ['kak'],
    "k(')am": ['kam'],
    "k(')an": ['kan'],
    "k(')ang": ['kang'],
    "k(')ap": ['kap'],
    "k(')at": ['kat'],
    "k(')au": ['kau'],
    "k(')ek": ['kek'],
    "k(')i(u/)": ['kiu'],
    "k(')ik": ['kik'],
    "k(')ing": ['king'],
    "k(')oi": ['koi'],
    "k(')ok": ['kok'],
    "k(')ong": ['kong'],
    "k(')uk": ['kuk'],
    "k(')ung": ['kung'],
    "k(a/)": ['gaa'],
    "k(a/)i": ['gaai'],
    "k(a/)k": ['gaak'],
    "k(a/)m": ['gaam'],
    "k(a/)n": ['gaan'],
    "k(a/)ng": ['gaang'],
    "k(a/)p": ['gaap'],
    "k(a/)t": ['gaat'],
    "k(a/)u": ['gaau'],
    "k(e/)": ['ge'],
    "k(e/)uk": ['goek'],
    "k(e/)ung": ['goeng'],
    "k(i/)": ['gei'],
    "k(i/)m": ['gim'],
    "k(i/)n": ['gin'],
    "k(i/)p": ['gip'],
    "k(i/)t": ['git'],
    "k(o\\)": ['gou'],
    "k(o\\)m": ['gam'],
    "k(o\\)p": ['gap'],
    "k(u/)": ['gu'],
    "k(u/)i": ['gui'],
    "k(u/)n": ['gun'],
    "k(u/)t": ['gut'],
    "k(u:)": ['geoi'],
    "k(u:)n": ['gyun'],
    "k(u:)t": ['gyut'],
    "k(u\\)": ['goe'],
    "kai": ['gai'],
    "kam": ['gam'],
    "kan": ['gan'],
    "kang": ['gang'],
    "kap": ['gap'],
    "kat": ['gat'],
    "kau": ['gau'],
    "kek": ['gek'],
    "keng": ['geng'],
    "ki(u/)": ['giu'],
    "kik": ['gik'],
    "king": ['ging'],
    "ko": ['go'],
    "koi": ['goi'],
    "kok": ['gok'],
    "kon": ['gon'],
    "kong": ['gong'],
    "kot": ['got'],
    "kuk": ['guk'],
    "kung": ['gung'],
    "kw(')(a/)": ['kwaa'],
    "kw(')(a/)k": ['kwaak'],
    "kw(')(a/)ng": ['kwaang'],
    "kw(')ai": ['kwai'],
    "kw(')an": ['kwan'],
    "kw(')ang": ['kwang'],
    "kw(')ik": ['kwik'],
    "kw(')ok": ['kwok'],
    "kw(')ong": ['kwong'],
    "kw(a/)": ['gwaa'],
    "kw(a/)i": ['gwaai'],
    "kw(a/)k": ['gwaak'],
    "kw(a/)n": ['gwaan'],
    "kw(a/)ng": ['gwaang'],
    "kw(a/)t": ['gwaat'],
    "kw(i/)t": ['gwit'],
    "kwai": ['gwai'],
    "kwan": ['gwan'],
    "kwang": ['gwang'],
    "kwat": ['gwat'],
    "kwik": ['gwik'],
    "kwing": ['gwing'],
    "kwo": ['gwo'],
    "kwok": ['gwok'],
    "kwong": ['gwong'],
    "l(a/)": ['laa'],
    "l(a/)i": ['laai'],
    "l(a/)k": ['laak'],
    "l(a/)m": ['laam'],
    "l(a/)n": ['laan'],
    "l(a/)ng": ['laang'],
    "l(a/)p": ['laap'],
    "l(a/)t": ['laat'],
    "l(a/)u": ['laau'],
    "l(e/)": ['le'],
    "l(e/)uk": ['loek'],
    "l(e/)ung": ['loeng'],
    "l(i/)": ['lei', 'li'],
    "l(i/)m": ['lim'],
    "l(i/)n": ['lin'],
    "l(i/)p": ['lip'],
    "l(i/)t": ['lit'],
    "l(o\\)": ['lou'],
    "l(u/)i": ['leoi'],
    "l(u:)": ['leoi'],
    "l(u:)n": ['lyun'],
    "l(u:)t": ['lyut'],
    "l(u\\)": ['loe'],
    "lai": ['lai'],
    "lak": ['lak'],
    "lam": ['lam'],
    "lan": ['lan'],
    "lang": ['lang'],
    "lap": ['lap'],
    "lat": ['lat'],
    "lau": ['lau'],
    "lek": ['lek'],
    "lem": ['lem'],
    "leng": ['leng'],
    "li(u/)": ['liu'],
    "lik": ['lik'],
    "ling": ['ling'],
    "lo": ['lo'],
    "loi": ['loi'],
    "lok": ['lok'],
    "long": ['long'],
    "lui": ['leoi'],
    "luk": ['luk'],
    "lun": ['leon'],
    "lung": ['lung'],
    "lut": ['leot'],
    "m(a/)": ['maa'],
    "m(a/)i": ['maai'],
    "m(a/)k": ['maak'],
    "m(a/)n": ['maan'],
    "m(a/)ng": ['maang'],
    "m(a/)t": ['maat'],
    "m(a/)u": ['maau'],
    "m(e/)": ['me'],
    "m(i/)": ['mei'],
    "m(i/)n": ['min'],
    "m(i/)t": ['mit'],
    "m(o\\)": ['mou'],
    "m(u/)i": ['mui'],
    "m(u/)n": ['mun'],
    "m(u/)t": ['mut'],
    "mai": ['mai'],
    "mak": ['mak'],
    "man": ['man'],
    "mang": ['mang'],
    "mat": ['mat'],
    "mau": ['mau'],
    "mek": ['mek'],
    "meng": ['meng'],
    "mi(u/)": ['miu'],
    "mik": ['mik'],
    "ming": ['ming'],
    "mo": ['mo'],
    "mok": ['mok'],
    "mong": ['mong'],
    "muk": ['muk'],
    "mung": ['mung'],
    "n(a/)": ['naa'],
    "n(a/)i": ['naai'],
    "n(a/)m": ['naam'],
    "n(a/)n": ['naan'],
    "n(a/)p": ['naap'],
    "n(a/)t": ['naat'],
    "n(a/)u": ['naau'],
    "n(e/)": ['ne'],
    "n(e/)ung": ['noeng'],
    "n(i/)": ['nei', 'ni'],
    "n(i/)m": ['nim'],
    "n(i/)n": ['nin'],
    "n(i/)p": ['nip'],
    "n(o\\)": ['nou'],
    "n(u:)": ['neoi'],
    "n(u:)n": ['nyun'],
    "nai": ['nai'],
    "nak": ['nak'],
    "nam": ['nam'],
    "nan": ['nan'],
    "nang": ['nang'],
    "nap": ['nap'],
    "nat": ['nat'],
    "nau": ['nau'],
    "neng": ['neng'],
    "ng": ['ng'],
    "ng(a/)": ['ngaa'],
    "ng(a/)i": ['ngaai'],
    "ng(a/)k": ['ngaak'],
    "ng(a/)m": ['ngaam'],
    "ng(a/)n": ['ngaan'],
    "ng(a/)ng": ['ngaang'],
    "ng(a/)p": ['ngaap'],
    "ng(a/)t": ['ngaat'],
    "ng(a/)u": ['ngaau'],
    "ng(e/)": ['nge'],
    "ng(i/)": ['ngi'],
    "ng(i/)t": ['ngit'],
    "ng(o\\)": ['ngou'],
    "ngai": ['ngai'],
    "ngak": ['ngak'],
    "ngam": ['ngam'],
    "ngan": ['ngan'],
    "ngap": ['ngap'],
    "ngat": ['ngat'],
    "ngau": ['ngau'],
    "ngo": ['ngo'],
    "ngoi": ['ngoi'],
    "ngok": ['ngok'],
    "ngon": ['ngon'],
    "ngong": ['ngong'],
    "ni(u/)": ['niu'],
    "nik": ['nik'],
    "ning": ['ning'],
    "no": ['no'],
    "noi": ['noi'],
    "nok": ['nok'],
    "nong": ['nong'],
    "nui": ['neoi'],
    "nuk": ['nuk'],
    "nun": ['neon'],
    "nung": ['nung'],
    "nut": ['neot'],
    "o": ['o'],
    "oi": ['oi'],
    "ok": ['ok'],
    "on": ['on'],
    "ong": ['ong'],
    "p(')(a/)": ['paa'],
    "p(')(a/)i": ['paai'],
    "p(')(a/)k": ['paak'],
    "p(')(a/)n": ['paan'],
    "p(')(a/)ng": ['paang'],
    "p(')(a/)u": ['paau'],
    "p(')(e/)": ['pe'],
    "p(')(i/)": ['pei'],
    "p(')(i/)n": ['pin'],
    "p(')(i/)t": ['pit'],
    "p(')(o\\)": ['pou'],
    "p(')(u/)i": ['pui'],
    "p(')(u/)n": ['pun'],
    "p(')(u/)t": ['put'],
    "p(')ai": ['pai'],
    "p(')ak": ['pak'],
    "p(')an": ['pan'],
    "p(')ang": ['pang'],
    "p(')at": ['pat'],
    "p(')au": ['pau'],
    "p(')ek": ['pek'],
    "p(')eng": ['peng'],
    "p(')i(u/)": ['piu'],
    "p(')ik": ['pik'],
    "p(')ing": ['ping'],
    "p(')o": ['po'],
    "p(')ok": ['pok'],
    "p(')ong": ['pong'],
    "p(')uk": ['puk'],
    "p(')ung": ['pung'],
    "p(a/)": ['baa'],
    "p(a/)i": ['baai'],
    "p(a/)k": ['baak'],
    "p(a/)n": ['baan'],
    "p(a/)ng": ['baang'],
    "p(a/)t": ['baat'],
    "p(a/)u": ['baau'],
    "p(e/)": ['be'],
    "p(i/)": ['bei'],
    "p(i/)n": ['bin'],
    "p(i/)t": ['bit'],
    "p(o\\)": ['bou'],
    "p(o\\)m": ['bam'],
    "p(o\\)p": ['bup'],
    "p(u/)i": ['bui'],
    "p(u/)n": ['bun'],
    "p(u/)t": ['but'],
    "pa": ['ba'],
    "pai": ['bai'],
    "pak": ['bak'],
    "pan": ['ban'],
    "pang": ['bang'],
    "pat": ['bat'],
    "pau": ['bau'],
    "peng": ['beng'],
    "pi(u/)": ['biu'],
    "pik": ['bik'],
    "ping": ['bing'],
    "po": ['bo'],
    "pok": ['bok'],
    "pong": ['bong'],
    "puk": ['buk'],
    "pung": ['bung'],
    "s(a/)": ['saa'],
    "s(a/)i": ['saai'],
    "s(a/)m": ['saam'],
    "s(a/)n": ['saan'],
    "s(a/)p": ['saap'],
    "s(a/)t": ['saat'],
    "s(e/)": ['se'],
    "s(e/)uk": ['soek'],
    "s(e/)ung": ['soeng'],
    "s(i/)n": ['sin'],
    "s(i/)p": ['sip'],
    "s(i/)t": ['sit'],
    "s(o\\)": ['sou'],
    "s(u/)": ['sou'],
    "s(u:)": ['seoi'],
    "s(u:)n": ['syun'],
    "s(u:)t": ['syut'],
    "s(u\\)": ['soe'],
    "sai": ['sai'],
    "sak": ['sak'],
    "sam": ['sam'],
    "san": ['san'],
    "sang": ['sang'],
    "sap": ['sap'],
    "sat": ['sat'],
    "sau": ['sau'],
    "sek": ['sek'],
    "seng": ['seng'],
    "sh(a/)": ['saa'],
    "sh(a/)i": ['saai'],
    "sh(a/)k": ['saak'],
    "sh(a/)m": ['saam'],
    "sh(a/)n": ['saan'],
    "sh(a/)ng": ['saang'],
    "sh(a/)p": ['saap'],
    "sh(a/)t": ['saat'],
    "sh(a/)u": ['saau'],
    "sh(e/)": ['se'],
    "sh(e/)uk": ['soek'],
    "sh(e/)ung": ['soeng'],
    "sh(i/)": ['si'],
    "sh(i/)m": ['sim'],
    "sh(i/)n": ['sin'],
    "sh(i/)p": ['sip'],
    "sh(i/)t": ['sit'],
    "sh(o\\)": ['sou'],
    "sh(u:)": ['syu'],
    "sh(u:)n": ['syun'],
    "sh(u:)t": ['syut'],
    "shai": ['sai'],
    "sham": ['sam'],
    "shan": ['san'],
    "shang": ['sang'],
    "shap": ['sap'],
    "shat": ['sat'],
    "shau": ['sau'],
    "shek": ['sek'],
    "sheng": ['seng'],
    "shi(u/)": ['siu'],
    "shik": ['sik'],
    "shing": ['sing'],
    "sho": ['so'],
    "shok": ['sok'],
    "shong": ['song'],
    "shui": ['seoi'],
    "shuk": ['suk'],
    "shun": ['seon'],
    "shung": ['sung'],
    "shut": ['seot'],
    "si(u/)": ['siu'],
    "sik": ['sik'],
    "sing": ['sing'],
    "so": ['so'],
    "soi": ['soi'],
    "sok": ['sok'],
    "song": ['song'],
    "sui": ['seoi'],
    "suk": ['suk'],
    "sun": ['seon'],
    "sung": ['sung'],
    "sut": ['seot'],
    "sz'": ['sei', 'si'],
    "t(')(a/)": ['taa'],
    "t(')(a/)i": ['taai'],
    "t(')(a/)m": ['taam'],
    "t(')(a/)n": ['taan'],
    "t(')(a/)p": ['taap'],
    "t(')(a/)t": ['taat'],
    "t(')(i/)m": ['tim'],
    "t(')(i/)n": ['tin'],
    "t(')(i/)p": ['tip'],
    "t(')(i/)t": ['tit'],
    "t(')(o\\)": ['tou'],
    "t(')(u/)i": ['teoi'],
    "t(')(u:)n": ['tyun'],
    "t(')(u:)t": ['tyut'],
    "t(')(u\\)": ['toe'],
    "t(')ai": ['tai'],
    "t(')am": ['tam'],
    "t(')an": ['tan'],
    "t(')ang": ['tang'],
    "t(')ap": ['tap'],
    "t(')au": ['tau'],
    "t(')ek": ['tek'],
    "t(')eng": ['teng'],
    "t(')i(u/)": ['tiu'],
    "t(')ik": ['tik'],
    "t(')ing": ['ting'],
    "t(')o": ['to'],
    "t(')oi": ['toi'],
    "t(')ok": ['tok'],
    "t(')ong": ['tong'],
    "t(')uk": ['tuk'],
    "t(')un": ['teon'],
    "t(')ung": ['tung'],
    "t(a/)": ['daa'],
    "t(a/)i": ['daai'],
    "t(a/)m": ['daam'],
    "t(a/)n": ['daan'],
    "t(a/)ng": ['daang'],
    "t(a/)p": ['daap'],
    "t(a/)t": ['daat'],
    "t(e/)": ['de'],
    "t(e/)uk": ['doek'],
    "t(e/)ung": ['doeng'],
    "t(i/)": ['dei', 'di'],
    "t(i/)m": ['dim'],
    "t(i/)n": ['din'],
    "t(i/)p": ['dip'],
    "t(i/)t": ['dit'],
    "t(o\\)": ['dou'],
    "t(o\\)m": ['dam'],
    "t(u/)i": ['deoi'],
    "t(u:)n": ['dyun'],
    "t(u:)t": ['dyut'],
    "t(u\\)": ['doe'],
    "tai": ['dai'],
    "tak": ['dak'],
    "tam": ['dam'],
    "tan": ['dan'],
    "tang": ['dang'],
    "tap": ['dap'],
    "tat": ['dat'],
    "tau": ['dau'],
    "tek": ['dek'],
    "teng": ['deng'],
    "ti(u/)": ['diu'],
    "tik": ['dik'],
    "ting": ['ding'],
    "to": ['do'],
    "toi": ['doi'],
    "tok": ['dok'],
    "tong": ['dong'],
    "ts(')(a/)k": ['caak'],
    "ts(')(a/)m": ['caam'],
    "ts(')(a/)n": ['caan'],
    "ts(')(a/)t": ['caat'],
    "ts(')(e/)": ['ce'],
    "ts(')(e/)uk": ['coek'],
    "ts(')(e/)ung": ['coeng'],
    "ts(')(i/)m": ['cim'],
    "ts(')(i/)n": ['cin'],
    "ts(')(i/)p": ['cip'],
    "ts(')(i/)t": ['cit'],
    "ts(')(o\\)": ['cou'],
    "ts(')(u/)i": ['ceoi'],
    "ts(')(u:)": ['ceoi'],
    "ts(')(u:)n": ['cyun'],
    "ts(')(u:)t": ['cyut'],
    "ts(')ai": ['cai'],
    "ts(')ak": ['cak'],
    "ts(')am": ['cam'],
    "ts(')an": ['can'],
    "ts(')ang": ['cang'],
    "ts(')ap": ['cap'],
    "ts(')at": ['cat'],
    "ts(')au": ['cau'],
    "ts(')ek": ['cek'],
    "ts(')eng": ['ceng'],
    "ts(')i(u/)": ['ciu'],
    "ts(')ik": ['cik'],
    "ts(')ing": ['cing'],
    "ts(')o": ['co'],
    "ts(')oi": ['coi'],
    "ts(')ok": ['cok'],
    "ts(')ong": ['cong'],
    "ts(')ui": ['ceoi'],
    "ts(')uk": ['cuk'],
    "ts(')un": ['ceon'],
    "ts(')ung": ['cung'],
    "ts(')z'": ['ci'],
    "ts(a/)": ['zaa'],
    "ts(a/)k": ['zaak'],
    "ts(a/)m": ['zaam'],
    "ts(a/)n": ['zaan'],
    "ts(a/)p": ['zaap'],
    "ts(a/)t": ['zaat'],
    "ts(e/)": ['ze'],
    "ts(e/)uk": ['zoek'],
    "ts(e/)ung": ['zoeng'],
    "ts(i/)m": ['zim'],
    "ts(i/)n": ['zin'],
    "ts(i/)p": ['zip'],
    "ts(i/)t": ['zit'],
    "ts(o\\)": ['zou'],
    "ts(u/)": ['zou'],
    "ts(u/)i": ['zeoi'],
    "ts(u:)": ['zeoi'],
    "ts(u:)n": ['zyun'],
    "ts(u:)t": ['zyut'],
    "tsai": ['zai'],
    "tsak": ['zak'],
    "tsam": ['zam'],
    "tsang": ['zang'],
    "tsap": ['zap'],
    "tsat": ['zat'],
    "tsau": ['zau'],
    "tsek": ['zek'],
    "tseng": ['zeng'],
    "tsi(u/)": ['ziu'],
    "tsik": ['zik'],
    "tsing": ['zing'],
    "tso": ['zo'],
    "tsoi": ['zoi'],
    "tsok": ['zok'],
    "tsong": ['zong'],
    "tsui": ['zeoi'],
    "tsuk": ['zuk'],
    "tsun": ['zeon'],
    "tsung": ['zung'],
    "tsut": ['zeot'],
    "tsz'": ['zi'],
    "tui": ['deoi'],
    "tuk": ['duk'],
    "tun": ['deon'],
    "tung": ['dung'],
    "tut": ['deot'],
    "uk": ['uk'],
    "ung": ['ung'],
    "w(a/)": ['waa'],
    "w(a/)i": ['waai'],
    "w(a/)k": ['waak'],
    "w(a/)n": ['waan'],
    "w(a/)ng": ['waang'],
    "w(a/)t": ['waat'],
    "w(i/)t": ['wit'],
    "wai": ['wai'],
    "wan": ['wan'],
    "wang": ['wang'],
    "wat": ['wat'],
    "wik": ['wik'],
    "wing": ['wing'],
    "wo": ['wo'],
    "wok": ['wok'],
    "wong": ['wong'],
    "y(a/)": ['jaa'],
    "y(a/)k": ['jaak'],
    "y(a/)ng": ['jaang'],
    "y(e/)": ['je'],
    "y(e/)uk": ['joek'],
    "y(e/)ung": ['joeng'],
    "yai": ['jai'],
    "yam": ['jam'],
    "yan": ['jan'],
    "yap": ['jap'],
    "yat": ['jat'],
    "yau": ['jau'],
    "yet": ['jet'],
    "yik": ['jik'],
    "ying": ['jing'],
    "yui": ['jeoi'],
    "yuk": ['juk'],
    "yun": ['jeon'],
    "yung": ['jung'],
}
CHARACTERS_FROM_VIGILANCE = {
    '[㔾巳]': '僊凞櫏熈褼蹮躚遷韆㟟䉦䙴',
    '[㡭]': '斷檵籪繼㡭䜝䠪',
    '[㬰臾]': '㳛',
    '[䍃(謠謡)]': '傜嗂媱徭愮暚榣櫾熎猺磘窰繇蘨鎐颻鰩鷂㒡㘥䁘䌊䍃䔄䠛䬙',
    '[丟丢]': '銩𠲍',
    '[义叉]': '紁芆㳗',
    '[争爭]': '埩婙棦瀞琤碀竫諍踭錚鬇鿇㬹䋫䍵䦛䱢𠲜𢛵𧶄',
    '[俞兪]': '匬堬崳愈愉揄歈毹毺渝瀭牏瑜瘉癒睮窬緰羭腧萮蕍蝓褕覦諭貐踰輸逾鄃鍮隃騟㓱㡏㢏㺄㼶䃋䄖䕆䜽䠼䤅䩱䬔䵉',
    '[兌兑]': '侻哾娧帨痥祱綐莌裞駾鮵㙂㟋䂱䓲䫄䬇䬈䬽',
    '[兖兗]': '萒',
    '[兹茲]': '嗞嬨嵫慈滋濨甆礠禌稵糍螆鎡鰦鶿鷀㘂㽧䈘䗹',
    '[冊册]': '珊笧粣跚銏䈀',
    '[別别]': '哵捌莂㭭䇷',
    '[勻匀]': '伨呁均憌抣昀枃汮畇盷笉筠荺蚐袀赹鈞鋆韵㚬䏛䝧𧥺',
    '[卉𠦄]': '倴喯奔捹枿泋渀莾蠎逩錛餴䯵𠱥',
    '[卧臥]': '䖙䭆',
    '[即卽]': '卿堲幯揤擳楖櫛瀄癤節莭蝍蠞鯽㑡㘉㦢㸅䐚䗻䲙䳭',
    '[叉㕚]': '慅搔溞瑵瘙糔蚤颾騷鰠鼜㮻㲧䁊',
    '[吿告]': '俈勂哠喾嚳峼悎慥捁晧梏浩澔焅牿皓硞祰窖筶簉糙聕艁誥诰造郜酷鋯锆靠頶鯌鵠鹄㬶㵆㸆䎋䎭䒃䔏䗢䚛䧊䧼䯻䶜',
    '[咎]': '倃偺厬咎喒揝昝晷櫜糌綹鯦麔鼛㰶㹾䓘䛮',
    '[囪囱]': '傯幒悤憁摠樬漗熜牕璁窗窻總聰蔥蟌謥鏓驄䉥䡯',
    '[夐敻]': '瓊矎藑觼讂',
    '[奥奧]': '噢墺嶴懊擙澳燠礇薁襖鐭隩鿫㜩㠗䉛䐿䜒䴈',
    '[尓尔]': '寳弥珎称覙迩靌鿟㟜㳽䟢',
    '[屏屛]': '偋塀幈摒竮𣖕',
    '[巤]': '儠巤擸爉犣獵臘蠟躐邋鑞镴鬣鱲㯿㲱㼃䁽䃳䉭䜲䝓䪉𫚭',
    '[并幷]': '偋剏剙垪塀姘幈庰恲拼摒栟洴渆皏硑竮絣缾聠艵荓蓱蛢誁賆跰郱鉼頩骿鮩鵧㔙㤣㻂䈂䑫䔊䦕䴵𣖕',
    '[开幵]': '侀咞型岍形揅枅汧硎茾荆荊蚈趼鉶鐦開雃鳽㕃㣜㭢㰢㼛䀘䄯䊙䍾䓑䗗䙹䢎䤯䵤',
    '[強强]': '勥嵹摾漒犟糨膙蔃襁謽鏹䃨䥒',
    '[彔录]': '娽椂氯琭盝睩碌箓簶籙粶菉觮趢逯邍醁騄鵦龣㖨㟤㪖㫽㯟㰘䃗䎑䎼䐂䘵䚄䟿䩮䰁䱚䴪',
    '[彥彦]': '偐喭嵃楌諺遃齴㘖',
    '[戯戱]': '㩬',
    '[敎教]': '嘋漖䃝',
    '[既旣]': '厩嘅廐慨摡槩櫭穊蔇鱀䀈䇒䊠䐴',
    '[昷𥁕]': '嗢塭殟瑥瘟蝹褞豱鎾鞰韞饂馧㬈㼔䯠',
    '[晉晋]': '搢榗溍瑨縉鄑㬐',
    '[朮术]': '剎弒怵樧沭炢秫絉蒁術訹述鉥鶐㺷㾁䘤䟣䢤',
    '[朵朶]': '刴垜媣尮挅朶杂染桗蒅趓跥躱雑㛆䑮䒳',
    '[林𣏟]': '劘嘛嚒嚤嚰塺嫲嬤嬷孊懡戂摩擵攠檾潸灖爢犘磨礳穈糜縻耱菻蔴藦蘑蘼醾醿釄靡饝髍魔麻麼麽麾麿黀黁黂㠧㦄㪔㸏䃺䊳䌕䕷䗫䜆䩋䭧䭩䯢䲈䳸䵇䵈䵉',
    '[止]': '些佌倵偨卸呰呲唌啙啣喍嘴埏夒夔姕娫娬巋巎巙庛延御挻斌柴梴橴欫此武歧歫歱歵歶歸泚涎潞烻犪狿獿玼珷璐疎疏疵皉眥眦砦硟碔祡禦筵篽簬籞紪紫綖胔脠茈莚蓹蔬蕗蘌蘬蘷虁虂虣蜑蜒蟕衘觜訾訿誕诞貲賦贇赀赋赟趴趵趶趷趹趺趻趼趽趾趿跀跁跂跃跄跅跆跇跈跉跊跋跌跍跎跏跐跑跒跓跔跕跖跗跘跙跚跛跜距跞跟跠跡跢跣跤跥跦跧跨跩跪跬跭跮路跰跱跲跳跴践跶跷跸跹跺跻跼跽跿踀踁踂踃踄踆踇踈踉踊踋踌踍踎踏踐踑踒踓踔踕踖踗踘踙踚踛踜踝踞踟踠踡踢踣踤踥踦踧踨踩踪踫踬踭踮踯踰踱踲踳踴踵踶踷踸踹踺踻踼踽踾踿蹀蹁蹂蹃蹄蹅蹆蹈蹉蹊蹋蹌蹍蹎蹏蹐蹑蹒蹓蹕蹖蹗蹘蹚蹛蹜蹝蹞蹟蹠蹡蹢蹣蹤蹥蹦蹧蹨蹪蹫蹬蹭蹮蹯蹰蹱蹲蹳蹴蹶蹸蹹蹺蹻蹼蹽蹾蹿躀躁躂躃躅躆躇躈躊躋躌躍躎躏躐躑躒躓躔躕躖躘躙躚躜躝躞躟躡躢躣躤躥躦躧躨躩躪郔鈭鋋錻鏴陚雌露頉頙頾頿飺駳骴髭鮆鯅鴜鵡鷺鹉鹭齜龇㒪㖢㗪㘹㝚㠿㡪㢟㧗㧘㫮㭰㯝㰣㱐㱓㱔㱕㱖㱗㹛㾚㾹䀽䂑䂣䓱䔝䔫䕫䕽䖪䗺䘣䘰䝾䟓䟔䟕䟖䟗䟘䟙䟚䟛䟜䟝䟞䟠䟡䟢䟣䟤䟥䟦䟧䟨䟩䟪䟬䟭䟮䟯䟰䟱䟲䟴䟵䟶䟷䟸䟹䟺䟻䟼䟽䟾䟿䠀䠁䠃䠄䠅䠆䠇䠈䠉䠊䠋䠌䠍䠎䠏䠐䠑䠒䠓䠔䠕䠖䠗䠘䠙䠚䠛䠜䠝䠞䠡䠣䠤䠥䠦䠧䠨䠩䠪䠫䠬䠭䠮䠯䠰䠱䣃䥏䧳䩥䳄𡀔𡖂𤴔𦈢𧾷𧿹𨀣𨀤𨁈𨂐𨂽𨂾𨃩𨅏𨅝𨆯𨈇𨭉𫄧𫚖',
    '[正]': '堽政晸竀鎠靕鴊㓻䈣䌉',
    '[毀毁]': '檓毀毁燬譭㩓䥣',
    '[毋母]': '毒瑇碡纛蝳䓯',
    '[沒没]': '沒沟没湚莈㻳',
    '[為爲]': '儰噅噕寪撝爳蘤蟡譌鄬㬙㺔䃣䈧䞈䦱䧦𠼮',
    '[產産]': '剷嵼摌滻簅薩虄鏟隡㦃㯆㹌䊲䐮',
    '[甾𱰭(菑葘)]': '㿳',
    '[直(値值)]': '嗭埴徝憄植殖淔犆直禃稙置㥀㨁㯰䐈',
    '[眞真]': '傎厧嗔嫃寘嵮搷攧滇瑱瘨癲瞋磌禛稹窴縝蒖衠謓蹎闐鬒黰齻㐤㣀㥲㰜䈯䐜䡩',
    '[示礻]': '榊礼礽社礿祀祁祂祄祅祆祇祈祉祊祋祌祍祏祐祑祒祓祔祕祖祗祘祙祚祛祜祝神祠祢祣祤祥祦祧祩祪祫祬祮祰祱祲祳祴祵祶祹祺祻祼祽祾祿禂禃禆禇禈禉禊禋禌禍禎福禐禑禒禓禔禕禖禗禘禙禚禛禝禞禟禠禡禢禣禤禥禧禨禩禪禫禬禭禮禯禰禱禲禳禴禵禶禷簶視鎺鰰鿅鿆㬕䀅䃼䃽䃾䃿䄀䄁䄂䄃䄄䄆䄇䄈䄉䄊䄋䄌䄍䄎䄏䄑䄒䄓䄔䄕䄖䄗䄘䄙䄚䄛䄜䄝䄞䄠䄡䄢䄣䄤䄥䔃䔗䕐䗝䨩䴪𡁜𡅏',
    '[禿秃]': '瀩痜穨蘈鋵鵚㿗䛢',  # not 亃僯剓噒嚟嫾嶙憐撛斴暽棃橉毇潾瀔熪燐犂獜璘瓈甐疄睝瞵磷禿秃秖秪移稠稳穀穐穞穭簃籶粅粦粷粼糌糓繗翷膦菞蔾藜蘒蘓褎謻蹸轔辚遴邌鄰錅鏻鑗隣頹頽颓驎鯬鱗鳞鵹麟黎黧鿚㔂㠟㥎㰀䄪䄴䅂䅓䅳䆇䉫䉻䊃䊅䊍䔟䖿䗲䚏䚬䫰䴻𬭸𬴊
    '[禸]': '偊偶勱勵厲喁嘱噙噧囄囆堣媀寓属嵎巁庽愚摛擒攡曞楀樆檎櫔歶渪湡漓澫濿灕燤爄爡犡瑀璃癘瞝瞩矋礪禑禲禸禹禺离禼禽竊竬篱籬糲縭缡耦聥腢萬萭蓠蕅藕蘺蝺螭蠄蠆蠇蠣褵謧贎踽躉遇邁鄅醨鍝隅離顒颙髃魑鰅鱱麶黐齲齵龋㒖㒧㒿㔉㙑㙖㝢㥥㦙㬂㰚㷒㷰㻦㼴䄔䄜䅻䊪䍠䍦䖁䘈䘍䙰䚤䜕䦸䨞䬜䴁𠻗𡂖𧢝𨯅',
    '[羡羨]': '檨㵪䢭',
    '[者]': '乽偖儲啫嘟堵墸奢奲媎屠帾廜撦擆斱暏暑曙楮橥櫡櫧櫫殾渚潳潴濐濖瀦煑煮猪琽瘏睹禇箸糬署翥者著蕏薯藷藸蝫蠩蠴褚覩觰諸譇豬賭赭踷躇都醏鍺鐯闍陼鯺鱪鱰鷵龧㒂㗯㥩㦋㨋㵔㵭㶆㸙䃴䊰䎞䐗䘄䠧䡤䣝䬡䰇䰞䰩䵭',
    '[聚]': '聚藂鄹驟㔌㵵䝒䠫',
    '[致]': '緻致㨖㮹㴛䞃䦯',
    '[臼𦥑]': '傁叟嗖嫂庾廋惥搜斔斞楰溲獀瘐瘦瞍腴膄臾艘萸蓃螋裒諛謏遚鄋醙鎪閰颼餿騪㔱㟬㥚㥰㪢㮴㲣㳫㵻䏂䕅䝿䢅䱸䳔䶾',
    '[舃舄]': '獡磶',
    '[興]': '嬹臖興䕟',
    '[良(郎郞)]': '剆勆啷塱嫏廊朗榔樃欴瑯蓈蓢螂郒鎯鿥鿾㓪㙟㮾㾿䱶𢲲',
    '[色(絶絕)]': '撧栬濪灔灧脃色艴艵艶艷蕝赩銫靘㔃㔢䒊䒋䒌䒍䒎䒏䒐䵥𠾼',
    '[衛衞]': '㦣',
    '[衮袞]': '磙㙥㨰䙛䜇',
    '[象𧰼]': '像勨嶑橡櫲潒蟓襐豫鐌鱌䂊䴂',
    '[賁]': '僨噴墳幩憤橨歕濆燌獖羵翸膹蕡蟦豶賁轒鐼隫饙馩鱝黂㱵㿎䒈䩿䴅',
    '[賣𧶠]': '儥凟匵嬻櫝殰瀆牘犢瓄皾竇續藚襩覿讀讟豄贕贖鑟韇韥黷䄣䢱𡂝',
    '[郷鄉鄕]': '嚮曏膷薌蠁響饗鱜㗽䦳',
    '[隙𨻶]': '隙𡁸',
    '[釁]': '亹斖爂爨璺舋虋釁㸑',
    '[靑青]': '倩儬凊啨圊埥婧寈崝情掅晴棈氰濪瀞猜皘睛碃箐篟精綪聙腈菁蒨蔳蜻請輤郬錆靔靕靖靗靘靚靛靜靝鯖鶄鼱㵾䑶䝼䨝䨼𡃁',
    '[麼麽]': '嚒懡',
    '[黃黄]': '僙儣兤嚝墴壙嫹廣彉彍懬懭撗擴斢曂曠櫎潢瀇熿爌獚獷璜癀矌磺礦穔穬簧纊蘣蘳蟥觵趪鄺鐄鑛鱑鷬黅黆黇黈黊黋黌㣴㶂㶇㼅䊣䊯䌙䐵䤑䪄䬝䮲䵃䵊䵋䵌䵍䵎䵏䵐',
    '[𠫓]': '俼充勶唷堉巰弃徹撤旈旒梳棄棛橀毓流淯澈焴珫琉瑬疏瞮硫統育艈茺蓅蔬蘛蜟裗轍逳酼醯銃鋶錥鎏鯍麍㐬㓍㛩㣃㤝㥔㧤㧧㬚㯙㲙㳘㳰㳿㵁㻙䋭䒆䖻䘪䘻䟲䟽𠫓𠾍',
    '[𦣝𦣞(煕熙)]': '姬媐宧巸弬洍茝賾頤㺇㺿㼢䇫䱌',
    '[𩙿飠]': '嚼欎欝灂爝爵皭穱籂蝕釂飢飣飤飥飦飩飪飫飭飯飰飳飴飵飶飷飹飻飼飽飾飿餀餁餂餃餄餅餆餇餉餌餎餏餑餒餓餔餕餖餗餘餙餚餛餜餝餞餟餠餡餢餣餤餦餧館餩餪餫餬餭餯餰餱餲餳餴餵餶餷餸餹餺餻餼餽餾餿饀饁饂饃饄饅饆饇饈饉饊饋饌饍饎饐饑饒饓饖饘饙饚饛饝饞饟饠饡饢㔲㔳㠨㩱㬭䂃䬢䬣䬦䬧䬨䬪䬫䬬䬮䬯䬰䬱䬲䬳䬴䬵䬶䬷䬹䬺䬻䬼䬽䬾䬿䭀䭂䭃䭄䭅䭇䭈䭉䭊䭋䭍䭎䭏䭐䭑䭒䭓䭔䭖䭗䭘䭙䭚䭛䭜䭝䭞䭟䭠䭡䭢䭣䭤䭥䭦䭧䭨䭩䶿𩜠𩟔',
}

COMMENTS_NECESSITY = '<#'
SCRIPTS_NECESSITY = '<script>'

WHITESPACE_RUN_PATTERN = re.compile(pattern=r'\s+')
DIGITS_PATTERN = re.compile(pattern='[0-9]+')
ROUND_BRACKETS_PATTERN = re.compile(pattern='[()]')
COMMENTS_PATTERN = re.compile(pattern=r'< (?P<hashes> \#+ ) .*? (?P=hashes) >', flags=re.DOTALL | re.VERBOSE)
SCRIPTS_PATTERN = re.compile(pattern='<script>.*?</script>', flags=re.DOTALL)
FULL_STOP_OR_CARET_PATTERN = re.compile(pattern='[.^]')
COMMA_THEN_SPACES_PATTERN = re.compile(pattern=',[ ]+')
UNICODE_CODE_POINT_PATTERN = re.compile(pattern='U[+][0-9A-F]{4,5}')

CHINESE_RUN_REGEX = '[⺀-〿㇀-㇯㐀-鿿豈-龎！-｠𠀀-𳑿]+'
CHINESE_RUN_PATTERN = re.compile(CHINESE_RUN_REGEX)
CLASSICAL_TONE_MARKERS = '\u302a\u302b\u302c\u302d'

INSERTION_PATTERN = re.compile(pattern='``.+``')
DELETION_PATTERN = re.compile(pattern='~~.+?~~')
WILLIAMS_TONE_PATTERN = re.compile(pattern=r'\([1-9]\)')
WILLIAMS_PAGE_SLUG_SUFFIX_PATTERN = re.compile(pattern=r'[|].*')
ROUND_BRACKETED_JYUTPING_PATTERN = re.compile(pattern=r'[ ]+ \( [a-z]+[1-6][-]?[1-6]? \)', flags=re.VERBOSE)

ENTRY_ITEM_PATTERN = re.compile(
    pattern=r'^ (?P<key>\S+) \n (?P<content> (?: [ ].*\n )* )',
    flags=re.MULTILINE | re.VERBOSE,
)
ENTRY_ITEM_KEY_GROUP = 'key'
ENTRY_ITEM_CONTENT_GROUP = 'content'

COMPOSITION_NECESSITY = '{'
COMPOSITION_PATTERN = re.compile(
    pattern=r'\{ (?P<character> \S ) = (?P<composition> \S+? ) \}',
    flags=re.VERBOSE,
)
COMPOSITION_CHARACTER_GROUP = 'character'
COMPOSITION_GROUP = 'composition'
COMPOSITION_REPL = r'\g<character>'

UNWANTED_FOR_WILLIAMS_TONELESS_PATTERN = re.compile(
    pattern=r'\([1-9]\) | ~~ | `` | [,?!^]',
    flags=re.VERBOSE,
)
UNWANTED_FOR_WILLIAMS_TONE_NUMBER_PATTERN = re.compile(
    pattern='[^1-9]',
)

REDUCED_CHARACTER_RUN_PATTERN = re.compile(
    pattern=r'^ (?: ~~ .+? ~~ )? `` (?P<reduced_character_run> \S+ ) `` $',
    flags=re.VERBOSE,
)
REDUCED_CHARACTER_RUN_REPL = r'\g<reduced_character_run>'

PARENTHETICAL_SUFFIX_PATTERN = re.compile(pattern='-(?P<sense>.*)')
PARENTHETICAL_SUFFIX_REPL = r'~(\g<sense>)'

ENTRY_PAGE_TITLE_PATTERN = re.compile(
    pattern=r'^\* %title --> (?P<title>[a-z]+)$',
    flags=re.MULTILINE,
)
ENTRY_PAGE_TITLE_GROUP = 'title'

PAGE_HEADING_PATTERN = re.compile(
    pattern=r'^ \# \{\.williams\} \s+ (?P<williams_run> .*? ) \s* \[\[ (?P<jyutping> [a-z]+ ) \]\] $',
    flags=re.MULTILINE | re.VERBOSE,
)
PAGE_HEADING_WILLIAMS_RUN_GROUP = 'williams_run'
PAGE_HEADING_JYUTPING_GROUP = 'jyutping'

PAGE_ENTRY_PATTERN = re.compile(
    pattern=r'<## /tones ##>\s+^\$\$\n(?P<content>.+?)^\$\$\n',
    flags=re.DOTALL | re.MULTILINE,
)
PAGE_ENTRY_CONTENT_GROUP = 'content'

PAGE_ENTRY_KEYS_PATTERN_READABLE = 'WH [WV] WP MP [C] [S] '
PAGE_ENTRY_KEYS_PATTERN_REGEX = re.sub(
    pattern=r'\[ (?P<optional_key> \S+ ) \] [ ]',
    repl=r'(?:\g<optional_key> )?',
    string=PAGE_ENTRY_KEYS_PATTERN_READABLE,
    flags=re.VERBOSE,
)
PAGE_ENTRY_KEYS_PATTERN = re.compile(
    pattern=PAGE_ENTRY_KEYS_PATTERN_REGEX,
)

PAGE_ENTRY_WILLIAMS_HEADING_ITEM_PATTERN = re.compile(
    pattern=r'^ [ ]+ - [ ] (?P<williams_run> \S+ )',
    flags=re.MULTILINE | re.VERBOSE,
)
PAGE_ENTRY_WILLIAMS_HEADING_RUN_GROUP = 'williams_run'

PAGE_ENTRY_JYUTPING_HEADING_ITEM_PATTERN = re.compile(
    pattern=r'^ [ ]+ - [ ] (?P<jyutping> \S+ )',
    flags=re.MULTILINE | re.VERBOSE,
)
PAGE_ENTRY_JYUTPING_HEADING_JYUTPING_GROUP = 'jyutping'

PAGE_ENTRY_SEE_ALSO_ITEM_PATTERN = re.compile(
    pattern=r'^ [ ]+ - [ ] (?P<content> \$ (?P<jyutping> [a-z]+ ) )',
    flags=re.MULTILINE | re.VERBOSE,
)
PAGE_ENTRY_SEE_ALSO_CONTENT_GROUP = 'content'
PAGE_ENTRY_SEE_ALSO_JYUTPING_GROUP = 'jyutping'

TONE_NAVIGATOR_PATTERN = re.compile(
    pattern='<## tones ##>.*?<## /tones ##>',
    flags=re.DOTALL,
)
INCIPIT_NAVIGATOR_PATTERN = re.compile(
    pattern='<## incipits ##>.*?<## /incipits ##>',
    flags=re.DOTALL,
)
ENTRY_INDEX_PATTERN = re.compile(
    pattern='<## entries ##>.*?<## /entries ##>',
    flags=re.DOTALL,
)

RADICAL_TABLE_PATTERN = re.compile(
    pattern=r'<## radical-(?P<radical>\S)-characters ##>.*?<## /radical-(?P=radical)-characters ##>',
    flags=re.DOTALL,
)
RADICAL_TABLE_RADICAL_GROUP = 'radical'

RENDERINGS_TABLE_PATTERN = re.compile(
    pattern='<## renderings-table ##>.*?<## /renderings-table ##>',
    flags=re.DOTALL,
)
TERMS_TABLE_PATTERN = re.compile(
    pattern='<## terms-table ##>.*?<## /terms-table ##>',
    flags=re.DOTALL,
)
WILLIAMS_TABLE_PATTERN = re.compile(
    pattern='<## williams-table ##>.*?<## /williams-table ##>',
    flags=re.DOTALL,
)

TONE_HEADING_PATTERN = re.compile(
    pattern=r'''
        ^ \#\# \{ \# (?P<tone_number> [1-6] ) \s+ \.williams \}
        \s+ (?P<williams_run> .*? )
        \s* \[\[ (?P<jyutping> [a-z]+ [1-6] ) \s+ (?P<chinese> \S+ ) \]\] $
    ''',
    flags=re.MULTILINE | re.VERBOSE,
)
TONE_HEADING_TONE_NUMBER_GROUP = 'tone_number'
TONE_HEADING_WILLIAMS_RUN_GROUP = 'williams_run'
TONE_HEADING_JYUTPING_GROUP = 'jyutping'
TONE_HEADING_CHINESE_GROUP = 'chinese'

CHARACTER_NAVIGATOR_PATTERN = re.compile(
    pattern='<## tone-(?P<tone_number>[1-6])-characters ##>.*?<## /tone-(?P=tone_number)-characters ##>',
    flags=re.DOTALL | re.MULTILINE,
)
CHARACTER_NAVIGATOR_TONE_NUMBER_GROUP = 'tone_number'

CHARACTER_ENTRY_PATTERN = re.compile(
    pattern=r'''
        ^ (?P<heading_content>
            [#]{3} (?P<addition> [+]? ) [ ]
            (?P<character_run> \S+ ) (?P<tone_number> [1-6] ) [ ][|][ ]
            (?P<williams_run> .*? ) [ ] \[\[ (?P<jyutping> [a-z]+[1-6] ) \]\]
        )
        \n\n
        ^ [$]{2} (?P<non_canonical> [.]? ) \n
        (?P<hint> (?: [ ][ ] <[#] .*? [#]> \n )? )
        (?P<entry_content> (?s: .+? ) )
        ^ [$]{2} \n
    ''',
    flags=re.MULTILINE | re.VERBOSE,
)
CHARACTER_ENTRY_HEADING_CONTENT_GROUP = 'heading_content'
CHARACTER_ENTRY_ADDITION_GROUP = 'addition'
CHARACTER_ENTRY_CHARACTER_RUN_GROUP = 'character_run'
CHARACTER_ENTRY_TONE_NUMBER_GROUP = 'tone_number'
CHARACTER_ENTRY_WILLIAMS_RUN_GROUP = 'williams_run'
CHARACTER_ENTRY_JYUTPING_GROUP = 'jyutping'
CHARACTER_ENTRY_NON_CANONICAL_GROUP = 'non_canonical'
CHARACTER_ENTRY_HINT_GROUP = 'hint'
CHARACTER_ENTRY_CONTENT_GROUP = 'entry_content'

CHARACTER_ENTRY_KEYS_PATTERN_READABLE = 'R U [H] [A] [T] [V] F W [C] [P] [L] [E] [S] '
CHARACTER_ENTRY_KEYS_PATTERN_REGEX = re.sub(
    pattern=r'\[ (?P<optional_key> \S+ ) \] [ ]',
    repl=r'(?:\g<optional_key> )?',
    string=CHARACTER_ENTRY_KEYS_PATTERN_READABLE,
    flags=re.VERBOSE,
)
CHARACTER_ENTRY_KEYS_PATTERN = re.compile(
    pattern=CHARACTER_ENTRY_KEYS_PATTERN_REGEX,
)

CHARACTER_ENTRY_RADICAL_STROKES_PATTERN = re.compile(
    pattern='^ [ ]+ (?P<radical_strokes_run> .*? ) $',
    flags=re.MULTILINE | re.VERBOSE,
)
CHARACTER_ENTRY_RADICAL_STROKES_RUN_GROUP = 'radical_strokes_run'

CHARACTER_ENTRY_ALTERNATIVE_FORM_ITEM_PATTERN = re.compile(
    pattern=r'^ [ ]+ - [ ] (?P<character_or_link> \S+ ) [ ]* (?P<qualifier> .*)',
    flags=re.MULTILINE | re.VERBOSE,
)
CHARACTER_ENTRY_ALTERNATIVE_FORM_CHARACTER_OR_LINK_GROUP = 'character_or_link'
CHARACTER_ENTRY_ALTERNATIVE_FORM_QUALIFIER_GROUP = 'qualifier'

CHARACTER_ENTRY_ETYMOLOGICAL_EQUIVALENTS_PATTERN = re.compile(
    pattern=r'\(etymologically same as (?P<link>\S+)\)',
)
CHARACTER_ENTRY_ETYMOLOGICAL_EQUIVALENT_LINK_GROUP = 'link'

CHARACTER_ENTRY_READING_VARIATION_ITEM_PATTERN = re.compile(
    pattern=r'^ [ ]+ - [ ] (?P<raw_jyutping> \S+ )',
    flags=re.MULTILINE | re.VERBOSE,
)
CHARACTER_ENTRY_READING_VARIATION_RAW_JYUTPING_GROUP = 'raw_jyutping'

CHARACTER_ENTRY_WILLIAMS_LOCATOR_PATTERN = re.compile(
    pattern=r'''
        ^ [ ]+ [-][ ]
        \[\[
            Page~(?P<page> \S+ )
            (?P<position> (?: [ ] (?: before | after) )? )
            (?P<entry_marker> (?: [ ][#] (?P<entry_number> [0-9]+ ) [:] )? )
            (?P<spaces> [ ]+ )
            (?P<headword_run> (?i: _[()a-z1-9_ ]+_ ) | [^\s;]+ (?: [ ] \( [a-z]+[1-6] \)[.] )? )
            (?P<clarification_run> .*? )
            (?P<redirection_run> (?: ;.*? )? )
        \]\]
    ''',
    flags=re.MULTILINE | re.VERBOSE,
)
CHARACTER_ENTRY_WILLIAMS_LOCATOR_PAGE_GROUP = 'page'
CHARACTER_ENTRY_WILLIAMS_LOCATOR_POSITION_GROUP = 'position'
CHARACTER_ENTRY_WILLIAMS_LOCATOR_ENTRY_MARKER_GROUP = 'entry_marker'
CHARACTER_ENTRY_WILLIAMS_LOCATOR_ENTRY_NUMBER_GROUP = 'entry_number'
CHARACTER_ENTRY_WILLIAMS_LOCATOR_SPACES_GROUP = 'spaces'
CHARACTER_ENTRY_WILLIAMS_LOCATOR_HEADWORD_RUN_GROUP = 'headword_run'
CHARACTER_ENTRY_WILLIAMS_LOCATOR_CLARIFICATION_RUN_GROUP = 'clarification_run'
CHARACTER_ENTRY_WILLIAMS_LOCATOR_REDIRECTION_RUN_GROUP = 'redirection_run'

CHARACTER_ENTRY_LITERARY_RENDERING_ITEM_PATTERN = re.compile(
    pattern=r'''
        ^ (?P<indentation> [ ]+ ) [*][ ]
        【 (?P<term> [^\s-]+ ) (?P<disambiguation_suffix> \S* ) 】
        [ ] \( (?P<baxter_content> .* ) \) \n
        (?P<sense_content> (?: (?P=indentation) [ ]+ .* \n)* )
    ''',
    flags = re.MULTILINE | re.VERBOSE,
)
CHARACTER_ENTRY_LITERARY_RENDERING_TERM_GROUP = 'term'
CHARACTER_ENTRY_LITERARY_RENDERING_DISAMBIGUATION_SUFFIX_GROUP = 'disambiguation_suffix'
CHARACTER_ENTRY_LITERARY_RENDERING_BAXTER_CONTENT_GROUP = 'baxter_content'
CHARACTER_ENTRY_LITERARY_RENDERING_SENSE_CONTENT_GROUP = 'sense_content'

CHARACTER_ENTRY_CANTONESE_ENTRY_ITEM_PATTERN = re.compile(
    pattern=r'''
        ^ [ ]+ [-][ ]
        【 (?P<term> [^\s-]+ ) (?P<disambiguation_suffix> \S* ) 】
        [ ] \( (?P<jyutping_content> .* ) \)
    ''',
    flags = re.MULTILINE | re.VERBOSE,
)
CHARACTER_ENTRY_CANTONESE_ENTRY_TERM_GROUP = 'term'
CHARACTER_ENTRY_CANTONESE_ENTRY_DISAMBIGUATION_SUFFIX_GROUP = 'disambiguation_suffix'
CHARACTER_ENTRY_CANTONESE_ENTRY_JYUTPING_CONTENT_GROUP = 'jyutping_content'

CHARACTER_ENTRY_SEE_ALSO_ITEM_PATTERN = re.compile(
    pattern=r'''
        ^ [ ]+ - [ ]
        (?P<content>
            (?P<opening_bracket> \( )?
            \$ (?P<character_content> \S+? ) (?P<jyutping> [a-z]+[1-6] )
            (?(opening_bracket) \) )
            .*
        )
    ''',
    flags=re.MULTILINE | re.VERBOSE,
)
CHARACTER_ENTRY_SEE_ALSO_CONTENT_GROUP = 'content'
CHARACTER_ENTRY_SEE_ALSO_OPENING_BRACKET_GROUP = 'opening_bracket'
CHARACTER_ENTRY_SEE_ALSO_CHARACTER_CONTENT_GROUP = 'character_content'
CHARACTER_ENTRY_SEE_ALSO_JYUTPING_GROUP = 'jyutping'

RADICAL_STROKES_PATTERN = re.compile(
    pattern=r'(?P<radical> \S ) [ ][+][ ] (?P<stroke_count> [0-9]+ )',
    flags=re.VERBOSE,
)
RADICAL_STROKES_RADICAL_GROUP = 'radical'
RADICAL_STROKES_STROKE_COUNT_GROUP = 'stroke_count'

ALTERNATIVE_FORM_LINK_PATTERN = re.compile(
    pattern=r'(?P<dollar> \$? ) (?P<character> \S ) (?P<tone> [1-6]? ) (?P<caret> \^? )',
    flags=re.VERBOSE,
)
ALTERNATIVE_FORM_LINK_DOLLAR_GROUP = 'dollar'
ALTERNATIVE_FORM_LINK_CHARACTER_GROUP = 'character'
ALTERNATIVE_FORM_LINK_TONE_GROUP = 'tone'
ALTERNATIVE_FORM_LINK_CARET_GROUP = 'caret'

READING_VARIATION_UNCHANGED_PATTERN = re.compile(
    pattern=r'(?P<jyutping> [a-z]+[1-6] ) (?P<caret> \^? )',
    flags=re.VERBOSE,
)
READING_VARIATION_UNCHANGED_JYUTPING_GROUP = 'jyutping'
READING_VARIATION_UNCHANGED_CARET_GROUP = 'caret'

READING_VARIATION_CHANGED_PATTERN = re.compile(
    pattern=r'''
        (?P<jyutping> (?P<unchanged_jyutping> [a-z]+[1-6] ) - (?P<changed_tone> [1-6] ) )
        (?P<caret> \^? )
    ''',
    flags=re.VERBOSE,
)
READING_VARIATION_CHANGED_JYUTPING_GROUP = 'jyutping'
READING_VARIATION_CHANGED_UNCHANGED_JYUTPING_GROUP = 'unchanged_jyutping'
READING_VARIATION_CHANGED_TONE_GROUP = 'changed_tone'
READING_VARIATION_CHANGED_CARET_GROUP = 'caret'

LINTING_TAB_NECESSITY = '\t'
LINTING_TAB_CONTEXT_PATTERN = re.compile(pattern=r'.*\t.*')

LINTING_NON_STRAIGHT_QUOTES = '‘’“”'
LINTING_NON_STRAIGHT_QUOTE_CONTEXT_PATTERN = re.compile(
    pattern=fr'\S* (?P<quote>[{LINTING_NON_STRAIGHT_QUOTES}]) \S*',
    flags=re.VERBOSE,
)
LINTING_NON_STRAIGHT_QUOTE_GROUP = 'quote'

LINTING_UNSPACED_CALENDAR_INITIALISMS = ['A.D.', 'B.C.']
LINTING_UNSPACED_CALENDAR_INITIALISMS_ALTERNATIVES = '|'.join(
    re.escape(initial)
    for initial in LINTING_UNSPACED_CALENDAR_INITIALISMS
)
LINTING_UNSPACED_CALENDAR_INITIALISMS_PATTERN = re.compile(
    pattern=fr'\S* (?P<unspaced_initialism> {LINTING_UNSPACED_CALENDAR_INITIALISMS_ALTERNATIVES}) \S*',
    flags=re.VERBOSE,
)
LINTING_UNSPACED_CALENDAR_INITIALISM_GROUP = 'unspaced_initialism'

LINTING_UNDOTTED_ABBREVIATIONS = ['lit', 'met']
LINTING_UNDOTTED_ABBREVIATIONS_ALTERNATIVES = '|'.join(
    re.escape(abbreviation)
    for abbreviation in LINTING_UNDOTTED_ABBREVIATIONS
)
LINTING_UNDOTTED_ABBREVIATIONS_PATTERN = re.compile(
    pattern=fr'\S* _ (?P<undotted_abbreviation> {LINTING_UNDOTTED_ABBREVIATIONS_ALTERNATIVES} ) _ \S*',
    flags=re.VERBOSE,
)
LINTING_UNDOTTED_ABBREVIATION_GROUP = 'undotted_abbreviation'

LINTING_CJK_COMPATIBILITY_IDEOGRAPH_CLASS = r'[\uF900-\uFAFF\U0002F800-\U0002FA1F]'
LINTING_CJK_COMPATIBILITY_IDEOGRAPH_PATTERN = re.compile(
    pattern=LINTING_CJK_COMPATIBILITY_IDEOGRAPH_CLASS,
)
LINTING_CJK_COMPATIBILITY_IDEOGRAPH_CONTEXT_PATTERN = re.compile(
    pattern=fr'\S*? (?P<character> {LINTING_CJK_COMPATIBILITY_IDEOGRAPH_CLASS} ) \S*',
    flags=re.VERBOSE,
)
LINTING_CJK_COMPATIBILITY_IDEOGRAPH_CONTEXT_CHARACTER_GROUP = 'character'

LINTING_NON_BMP_CHARACTER_CLASS = '[𠀀-𳑿]'
LINTING_COMPOSITION_WHITELISTED_PRIMITIVES = '𠂇𠂉𠂢𠃊𠄌𠆢𠔿𠘨𠦄𠫓𠬝𡈼𢦏𣏟𤣥𤣩𤴔𥫗𦈢𦣝𦣞𦥑𧰼𧶠𧾷𨸏𩙿'
LINTING_COMPOSITION_EXEMPT_PATTERN = re.compile(
    pattern='|'.join([
        r'\{ \S = \S+? \}',
        fr'\# cantonese - {CHINESE_RUN_REGEX}',
    ]),
    flags=re.VERBOSE,
)
LINTING_COMPOSITION_PATTERN = re.compile(
    pattern=fr'(?P<character> {LINTING_NON_BMP_CHARACTER_CLASS} ) (?! [@^] )',
    flags=re.VERBOSE,
)
LINTING_COMPOSITION_CONTEXT_PATTERN = re.compile(
    pattern=fr'\S* (?P<character> {LINTING_NON_BMP_CHARACTER_CLASS} ) (?! [@^] ) \S*',
    flags=re.VERBOSE,
)
LINTING_COMPOSITION_CONTEXT_CHARACTER_GROUP = 'character'

LINTING_CJK_VARIANT_SELECTOR_CLASS = r'[\uFE00-\uFE0F]'
LINTING_CJK_VARIANT_SELECTOR_PATTERN = re.compile(
    pattern=LINTING_CJK_VARIANT_SELECTOR_CLASS,
)
LINTING_CJK_VARIANT_SELECTOR_CONTEXT_PATTERN = re.compile(
    pattern=fr'\S* (?P<character>.) {LINTING_CJK_VARIANT_SELECTOR_CLASS} \S*',
    flags=re.VERBOSE,
)
LINTING_CJK_VARIANT_SELECTOR_CONTEXT_CHARACTER_GROUP = 'character'

LINTING_INSERTION_DELETION_MARKERS = ['[[', '``', '<ins', '~~', '<del']
LINTING_INSERTION_DELETION_EXEMPT_PATTERN = re.compile(
    pattern='|'.join([
        # Syntax
        r'< (?P<backticks> `+ ) (?s: .+? ) (?P=backticks) > ',  # literals
        r'< (?P<hashes> \#+ ) (?s: .+? ) (?P=hashes) > ',  # comments
        r'^ \# \{\.williams\} \s+ .*? \[\[ [a-z]+ \]\] $',  # page headings
        r'^ \#\# \{ \# [1-6] \s+ \.williams \} \s+ .*? \[\[ [a-z]+ [1-6] \s+ \S+ \]\] $',  # tone headings
        r'^ [#]{3} [+]? [ ] \S+ [1-6] [ ][|][ ] .*? [ ] \[\[ [a-z]+[1-6] \]\] $',  # character entry headings
        r'^ (?: WH | WV | WP | W ) \n (?: [ ].*\n )*',  # Williams entry items
        r'''
            ^ (?P<block_delimiter> [-+='"|]{2,} ) \{ \.williams (?: \s .*? )? \} \n
            (?s: .*? ) \n
            (?P=block_delimiter) $
        ''',
        r'<span [ ] class="williams"> .*? </span>',
        # Contextual non-insertions
        re.escape('[[Not applicable]]'),
        re.escape('[[Not present]]'),
        r'\[\[None;.*?\]\]',
    ]),
    flags=re.MULTILINE | re.VERBOSE,
)
LINTING_INSERTION_CONTEXT_PATTERN = re.compile(
    pattern=r'.* (?: \[\[ | `` | <ins ) .*',
    flags=re.VERBOSE,
)
LINTING_DELETION_CONTEXT_PATTERN = re.compile(
    pattern=r'.* (?: ~~ | <del ) .*',
    flags=re.VERBOSE,
)

LINTING_REDUPLICATED_EDIT_PATTERN = re.compile(
    pattern=r'~~(?P<old_run>.*?)~~ [ ]+ ``(?P<new_run>.*?)`` [ ]+ ~~(?P=old_run)~~ [ ]+ ``(?P=new_run)``',
    flags=re.VERBOSE,
)
LINTING_REDUPLICATED_EDIT_OLD_RUN_GROUP = 'old_run'
LINTING_REDUPLICATED_EDIT_NEW_RUN_GROUP = 'new_run'

LINTING_RADICAL_CONTEXT_PATTERN = re.compile(
    pattern=r'\S* (?P<code_point> U[+] 2F[0-9A-F]{2} ) [ ]+ (?P<character> \S )',
    flags=re.VERBOSE,
)
LINTING_RADICAL_CONTEXT_CODE_POINT_GROUP = 'code_point'
LINTING_RADICAL_CONTEXT_CHARACTER_GROUP = 'character'

LINTING_BAD_ENTERING_TONE_REGEX = r'[ptk] \([1-6]\)'
LINTING_BAD_ENTERING_TONE_PATTERN = re.compile(
    pattern=LINTING_BAD_ENTERING_TONE_REGEX,
    flags=re.VERBOSE,
)
LINTING_BAD_ENTERING_TONE_RUN_PATTERN = re.compile(
    pattern=fr'\S+ {LINTING_BAD_ENTERING_TONE_REGEX}',
    flags=re.VERBOSE,
)

LINTING_BAD_WILLIAMS_LEFT_TONE_PATTERN = re.compile(
    pattern=r'[^_] \([1245]\) [_ ]',
    flags=re.VERBOSE,
)
LINTING_BAD_WILLIAMS_LEFT_TONE_RUN_PATTERN = re.compile(
    pattern=r'\S* (?<! _ ) \([1245]\) [_ ]',
    flags=re.VERBOSE,
)
LINTING_BAD_WILLIAMS_RIGHT_TONE_RUN_PATTERN = re.compile(
    pattern=r'[_ ] \([36789]\) (?! _ ) \S*',
    flags=re.VERBOSE,
)

# Allowing false positive (in `two_characters_before`) is faster than using a negative lookbehind
LINTING_WILLIAMS_INITIAL_ASPIRATE_PATTERN = re.compile(
    pattern=r"\S* (?P<two_characters_before> .. ) \('\) \S*",
    flags=re.IGNORECASE | re.VERBOSE,
)
LINTING_WILLIAMS_INITIAL_ASPIRATE_TWO_CHARACTERS_BEFORE_GROUP = 'two_characters_before'
LINTING_WILLIAMS_INITIAL_ASPIRATE_FALSE_POSITIVE_PATTERN = re.compile(
    pattern=r'.p | .t | .k | kw | ts | ch | `` | .\^',
    flags=re.DOTALL | re.IGNORECASE | re.VERBOSE,
)

LINTING_WILLIAMS_TONE_45_ASPIRATE_RUN_PATTERN = re.compile(
    pattern=r"\([45]\) (?: p | t(?!s) | k(?!w) | kw | ts | ch) (?! \('\) ) \S+",
    flags=re.IGNORECASE | re.VERBOSE,
)
LINTING_WILLIAMS_TONE_6_ASPIRATE_RUN_PATTERN = re.compile(
    pattern=r"(?: p | t | k | kw | ts | ch) \('\) (?! \^ ) \S+ \(6\)",
    flags=re.IGNORECASE | re.VERBOSE,
)

LINTING_WILLIAMS_BAD_DIPHTHONGS = ['(i/)u', 'u(i/)']
LINTING_WILLIAMS_BAD_DIPHTHONG_CONTEXT_PATTERN = re.compile(
    pattern=r"\S* (?P<diphthong> \(i/\)u | u\(i/\) ) \S*",
    flags=re.IGNORECASE | re.VERBOSE,
)
LINTING_WILLIAMS_BAD_DIPHTHONG_GROUP = 'diphthong'

LINTING_WILLIAMS_BAD_NASAL_SYLLABLES = ["m'", "ng'"]
LINTING_WILLIAMS_BAD_NASAL_APOSTROPHE_CONTEXT_PATTERN = re.compile(
    pattern=r"\S* (?: m | ng ) ' \S*",
    flags=re.IGNORECASE | re.VERBOSE,
)

LINTING_WILLIAMS_BAD_APICAL_APOSTROPHE_PATTERN = re.compile(
    pattern=r"sz [^'`^]",
    flags=re.IGNORECASE | re.VERBOSE,
)
LINTING_WILLIAMS_BAD_APICAL_APOSTROPHE_RUN_PATTERN = re.compile(
    pattern=r"\S* sz [^'`^] \S*",
    flags=re.IGNORECASE | re.VERBOSE,
)

LINTING_UNALIASED_JYUTPING_ENTERING_TONE_RUN_PATTERN = re.compile(
    pattern=r'(?<! [</] ) \b [a-z]+ [789] \b',
    flags=re.IGNORECASE | re.VERBOSE,
)
LINTING_MISSPELT_JYUTPING_YOD_RUN_PATTERN = re.compile(
    pattern=r'\b y [a-z]* [1-6] \b',
    flags=re.IGNORECASE | re.VERBOSE,
)

LINTING_DUAL_ROMANISATION_PATTERN = re.compile(
    pattern=r'''
        (?: _ | [<][|] )
            (?: [(][|] _or_ \s+ )?
            (?P<williams> \S [^_|\n]*? \S )
        (?: (?P<close_before_punctuation> _ )? | [|][>] )
        \s+
        (?: \[\[ | \( )
            (?P<jyutping_caret> \^? )
            (?P<jyutping> [a-z1-6 -]+ )
            (?P<character_content> [^a-z1-6 \]\)]*? )
            (?P<character_caret> \^? )
        (?: \]\] | \) )
        (?: \s+ \[\[ Kangxi .*? \]\] )?
        (?(close_before_punctuation) | [);] _ )
    ''',
    flags=re.VERBOSE,
)
LINTING_DUAL_ROMANISATION_JYUTPING_CARET_GROUP = 'jyutping_caret'
LINTING_DUAL_ROMANISATION_WILLIAMS_GROUP = 'williams'
LINTING_DUAL_ROMANISATION_JYUTPING_GROUP = 'jyutping'
LINTING_DUAL_ROMANISATION_CHARACTER_CONTENT_GROUP = 'character_content'
LINTING_DUAL_ROMANISATION_CHARACTER_CARET_GROUP = 'character_caret'

LINTING_COMPONENT_BESIDE_OPERATORS = '⿰⿲'
LINTING_COMPONENTS_NON_BESIDE = '牛王糸言金'
LINTING_COMPONENTS_BESIDE = '牜𤣩糹訁釒'

LINTING_COMPONENT_BESIDE_PATTERN = re.compile(
    pattern=f'''
        [{LINTING_COMPONENT_BESIDE_OPERATORS}]
        [{LINTING_COMPONENTS_NON_BESIDE}] (?! @ )
    ''',
    flags=re.VERBOSE,
)
LINTING_COMPONENT_BESIDE_CONTEXT_PATTERN = re.compile(
    pattern=fr'''
        \S*
        (?P<operator> [{LINTING_COMPONENT_BESIDE_OPERATORS}] )
        (?P<component> [{LINTING_COMPONENTS_NON_BESIDE}] ) (?! @ ) \S*
    ''',
    flags=re.VERBOSE,
)
LINTING_COMPONENT_BESIDE_OPERATOR_GROUP = 'operator'
LINTING_COMPONENT_BESIDE_COMPONENT_GROUP = 'component'

LINTING_BACKTICKED_WILLIAMS_TONE_PATTERN = re.compile(
    pattern=r'(?P<backticks> (?: `` )? ) \([1-9]\) (?P=backticks)',
    flags=re.VERBOSE,
)

LINTING_RESIDUAL_STROKES_ASSUMED_PATTERN = re.compile(
    pattern=r'[+] (?P<assumed_count> [0-9]+ ) [ ] assumed (?: [ ] here )?',
    flags=re.VERBOSE,
)
LINTING_RESIDUAL_STROKES_ASSUMED_COUNT_GROUP = 'assumed_count'

LINTING_CONSECUTIVE_LISTS_PATTERN = re.compile(
    pattern=r'^ [ ]+ (?P<equals_fence> [=]{2,} ) [=]* \n [ ]+ (?P=equals_fence) $',
    flags=re.MULTILINE | re.VERBOSE,
)

LINTING_ELLIPSIS_ITEM = "- [[...]]"
LINTING_UNPUNCTUATED_ELLIPSIS_ITEM_PATTERN = re.compile(
    pattern=f'^[ ]+{re.escape(LINTING_ELLIPSIS_ITEM)}$',
    flags=re.MULTILINE,
)

LINTING_WILLIAMS_UNWANTED_COMMA_PATTERN = re.compile(
    pattern=r'''
        _ \S[^_\n]*? (?: \([36789]\) | ' ) (?: ~~ \s* `` [^~\n]*? `` )? _  # Williams romanisation
        \s+
        \[\[ [^\[\n]+? \]\]  # supplied Jyutping
        (?: \s+ \[\[ .*? \]\] )?  # supplied Kangxi with punctuation
        ,  # unwanted comma
    ''',
    flags=re.VERBOSE,
)
LINTING_WILLIAMS_MISSING_COMMA_PATTERN = re.compile(
    pattern=r'''
        _ \S[^_\n]*? \([1245]\) \S+ [^'`] (?: ~~ \s* `` [^~\n]*? `` )? _  # Williams romanisation
        \s+
        \[\[ .+? \]\]  # supplied Jyutping
        (?! \s+ \[\[ .*? \]\] \S )  # supplied Kangxi with punctuation
        \s  # missing comma
    ''',
    flags=re.VERBOSE,
)
LINTING_WILLIAMS_UNITALICISED_SEMICOLON_PATTERN = re.compile(
    pattern=r'''
        _ \S [^_\n]*? _  # Williams romanisation
        \s+
        \[\[ .+? \]\]  # supplied Jyutping
        (?! \s+ \[\[ .*? \]\] \S )  # supplied Kangxi with punctuation
        ;  # unitalicised semicolon
    ''',
    flags=re.VERBOSE,
)

LINTING_WILLIAMS_LOCATED_ITEM_PATTERN = re.compile(
    pattern=r'''
        ^ [ ]+ [-][ ] \[\[ Page~\S+ [ ] (?P<headword_run> .*? ) \]\] \n
        (?P<item_content> (?s: .*? ) )
        (?= ^ [ ]+ [-][ ] \[\[ Page~\S+ [ ] .*? \]\] \n | \Z )
    ''',
    flags=re.MULTILINE | re.VERBOSE,
)
LINTING_WILLIAMS_LOCATED_ITEM_HEADWORD_RUN_GROUP = 'headword_run'
LINTING_WILLIAMS_LOCATED_ITEM_CONTENT_GROUP = 'item_content'

LINTING_ANNOTATION_WITH_HEADWORD_PATTERN = re.compile(
    pattern=r'\[\[(?P<source>Kangxi|Fan Wan) \{?(?P<annotation_character>\S)\S*?(?<!\^): .*?\]\]'
)
LINTING_ANNOTATION_WITH_HEADWORD_SOURCE_GROUP = 'source'
LINTING_ANNOTATION_WITH_HEADWORD_CHARACTER_GROUP = 'annotation_character'

LINTING_ANNOTATION_WITHOUT_HEADWORD_PATTERN = re.compile(
    pattern=r'\[\[(?P<source>Kangxi|Fan Wan): .*?\]\]',
)
LINTING_ANNOTATION_WITHOUT_HEADWORD_SOURCE_GROUP = 'source'

LINTING_RENDERING_SENSE_PATTERN = re.compile(
    pattern=r'^[ ]+ - [ ]+ \( (?P<sense_type> \S+?) \) [ ]* (?P<sense_renderings> .* )',
    flags=re.MULTILINE | re.VERBOSE,
)
LINTING_RENDERING_SENSE_TYPE_GROUP = 'sense_type'
LINTING_RENDERING_SENSE_RENDERINGS_GROUP = 'sense_renderings'

LINTING_JYUTPING_ITEM_PATTERN = re.compile(
    pattern=r'''
        - [ ]+
        (?P<character_content> \S+ )
        \s+
        \( (?P<jyutping> .*? ) \)
    ''',
    flags=re.VERBOSE,
)
LINTING_JYUTPING_ITEM_CHARACTER_CONTENT_GROUP = 'character_content'
LINTING_JYUTPING_ITEM_JYUTPING_GROUP = 'jyutping'

LINTING_LENTICULAR_BRACKETED_TERM_PATTERN = re.compile(
    pattern=r'【 (?P<term> [^\s-]+ ) \S* 】',
    flags=re.VERBOSE,
)
LINTING_LENTICULAR_BRACKETED_TERM_REPL = r'\g<term>'

LINTING_W_CONTENT_CANONICAL_ITEM_PATTERN = re.compile(
    pattern=r'^ [ ]+ (?: [-][ ] (?! \[\[Page | ~~ .*? ~~$ ) | [A-Z_] )',
    flags=re.MULTILINE | re.VERBOSE,
)
LINTING_P_CONTENT_ITEM_PATTERN = re.compile(
    pattern='^[ ]+1[.].*',
    flags=re.MULTILINE,
)

LINTING_ALTERNATIVE_FORM_REDIRECT_PATTERN = re.compile(
    pattern=r'(?i:Alternative form).*See (?P<potential_target>.*)',
)
LINTING_ALTERNATIVE_FORM_POTENTIAL_TARGET_GROUP = 'potential_target'

LINTING_READING_VARIATION_REDIRECT_PATTERN = re.compile(
    pattern=r'(?i:Reading variation).*See (?P<potential_target>.*)',
)
LINTING_READING_VARIATION_POTENTIAL_TARGET_GROUP = 'potential_target'

LINTING_LINK_PATTERN = re.compile(
    pattern=r'\$ (?P<link_character_content> \S+? ) (?P<link_jyutping> [a-z]+[1-6] )',
    flags=re.VERBOSE,
)
LINTING_LINK_CHARACTER_CONTENT_GROUP = 'link_character_content'
LINTING_LINK_JYUTPING_GROUP = 'link_jyutping'

INDEXING_ELLIPSIS_ITEM_NECESSITY = '[[...]]'
INDEXING_ELLIPSIS_ITEM_PATTERN = re.compile(
    pattern=r'[- ] \[\[\.\.\.\]\][;.\n]'
)
INDEXING_REDIRECTION_PATTERN = re.compile(
    pattern=r'(?: \( | \[\[ | [0-9]+[.][ ] ) (?-x:Alternative form|Reading variation|Otherwise,) .*',
    flags=re.VERBOSE,
)

INDEXING_LINK_NECESSITY = '$'
INDEXING_PAGE_LINK_PATTERN = re.compile(
    pattern='[$] (?P<jyutping> [a-z]+ )',
    flags=re.VERBOSE,
)
INDEXING_PAGE_LINK_REPL = r'\g<jyutping>'

INDEXING_ENTRY_LINK_PATTERN = re.compile(
    pattern=r'[$] (?P<headword> [^\s0-9] ) (?P<jyutping> [a-z]+ ) (?P<tone_number> [1-6] )',
    flags=re.VERBOSE,
)
INDEXING_ENTRY_LINK_REPL = r'\g<headword> \g<jyutping>\g<tone_number>'

INDEXING_LOCAL_ENTRY_LINK_PATTERN = re.compile(
    pattern=r'[$] (?P<headword> [^\s0-9] ) (?P<tone_number> [1-6] )',
    flags=re.VERBOSE,
)
INDEXING_LOCAL_ENTRY_LINK_REPL = r'\g<headword>'

INDEXING_SPECIFIED_LINK_NECESSITY = ']('
INDEXING_SPECIFIED_LINK_PATTERN = re.compile(
    pattern=r'\[ (?P<text> [^\[\]]+? ) \] \( .+? \)',
    flags=re.VERBOSE,
)
INDEXING_SPECIFIED_LINK_REPL = r'\g<text>'

INDEXING_REFERENCED_LINK_NECESSITY = ']['
INDEXING_REFERENCED_LINK_PATTERN = re.compile(
    pattern=r'\[ (?P<text> [^\[\]]+? ) \] \[ .+? \]',
    flags=re.VERBOSE,
)
INDEXING_REFERENCED_LINK_REPL = r'\g<text>'

INDEXING_BAXTER_NOTATION_NECESSITY = '(`'
INDEXING_BAXTER_NOTATION_PATTERN = re.compile(
    pattern=r"\(` (?P<baxter> [ 'a-z+XH]+ ) `\)",
    flags=re.VERBOSE,
)
INDEXING_BAXTER_NOTATION_REPL = r'(\g<baxter>)'

INDEXING_NON_BREAKING_SPACE_NECESSITY = '~'
INDEXING_NON_BREAKING_SPACE_PATTERN = re.compile(
    pattern='(?<!~)~(?!~)',
)

INDEXING_BROAD_RIMES_NECESSITY = 'B'
INDEXING_BROAD_RIMES_PATTERN = re.compile(
    pattern='B[1-5][.][a-z0-9]+ ',
)
INDEXING_BROAD_RIMES_REPL = '《廣韻》'

INDEXING_COLLECTED_RIMES_NECESSITY = 'C.'
INDEXING_COLLECTED_RIMES_PATTERN = re.compile(
    pattern='C[.][0-9]+[.]cn/n?[0-9]+',
)
INDEXING_COLLECTED_RIMES_REPL = '《集韻》'

INDEXING_BLOCK_FENCE_PATTERN = re.compile(
    pattern='["=+-]{2,}$',
    flags=re.MULTILINE,
)
INDEXING_NUMBERED_ITEM_PATTERN = re.compile(
    pattern=r'[0-9]+\. ',
)
INDEXING_BACKSLASH_CONTINUATION_PATTERN = re.compile(
    pattern=r'[ ]* \\ [ ]* \n [ ]*',
    flags=re.MULTILINE | re.VERBOSE,
)

INDEXING_LANG_ATTRIBUTE_NECESSITY = '{lang='
INDEXING_LANG_ATTRIBUTE_PATTERN = re.compile(
    pattern=r'\{lang=\S+\}',
)

INDEXING_INS_NECESSITY = 'ins>'
INDEXING_INS_OPENING_PATTERN = re.compile(
    pattern=r'<ins>\s+',
)
INDEXING_INS_CLOSING_PATTERN = re.compile(
    pattern=r'\s+</ins>',
)
INDEXING_INS_REPL = '``'

INDEXING_DEL_NECESSITY = 'del>'
INDEXING_DEL_OPENING_PATTERN = re.compile(
    pattern=r'<del>\s+',
)
INDEXING_DEL_CLOSING_PATTERN = re.compile(
    pattern=r'\s+</del>',
)
INDEXING_DEL_REPL = '~~'

INDEXING_DELETION_EDIT_NECESSITY = '~~'
INDEXING_INSERTION_EDIT_NECESSITY = '``'
INDEXING_REDUNDANT_EDIT_PATTERN = re.compile(
    pattern='~~(?P<run>.*?)~~ [ ]? ``(?P=run)``',
    flags=re.VERBOSE,
)
INDEXING_REDUNDANT_EDIT_REPL = r'\g<run>'


class Utilities:
    @staticmethod
    def flatten_nested_list(nested_list: list) -> Iterable:
        for element in nested_list:
            if isinstance(element, list):
                yield from Utilities.flatten_nested_list(element)
            else:
                yield element

    @staticmethod
    def nested_newline_join(nested_list: list) -> str:
        return '\n'.join(Utilities.flatten_nested_list(nested_list))

    @staticmethod
    def literal_replacement_pattern(content: str) -> str:
        return content.replace('\\', r'\\')

    @staticmethod
    def unicode_code_point(character: str) -> str:
        return f'U+{ord(character):X}'

    @staticmethod
    def collate_firsts_by_second(pairs: Iterable[tuple[T1, T2]]) -> dict[T2, list[T1]]:
        firsts_from_second: dict[T2, list[T1]] = defaultdict(list)

        for first, second in pairs:
            firsts_from_second[second].append(first)

        return dict(firsts_from_second)

    @staticmethod
    def collate_first_by_second_by_third(triples: Iterable[tuple[T1, T2, T3]]) -> dict[T3, dict[T2, T1]]:
        first_from_second_from_third: dict[T3, dict[T2, T1]] = defaultdict(dict)

        for first, second, third in triples:
            first_from_second_from_third[third][second] = first

        return dict(first_from_second_from_third)

    @staticmethod
    def nice_json_string(object_) -> str:
        return (
            json.dumps(object_, ensure_ascii=False, indent=0, separators=(',', ':'))
            + '\n'
        )


class CmdIdioms:
    @staticmethod
    def strip_comments(content: str) -> str:
        # Fast elimination of negative cases
        if COMMENTS_NECESSITY not in content:
            return content

        return COMMENTS_PATTERN.sub(repl='', string=content)

    @staticmethod
    def strip_scripts(content: str) -> str:
        # Fast elimination of negative cases
        if SCRIPTS_NECESSITY not in content:
            return content

        return SCRIPTS_PATTERN.sub(repl='', string=content)

    @staticmethod
    def parse_entry_items(content: str) -> dict[str, str]:
        return {
            key: content
            for match in ENTRY_ITEM_PATTERN.finditer(string=content)
            if (
                key := match.group(ENTRY_ITEM_KEY_GROUP),
                content := match.group(ENTRY_ITEM_CONTENT_GROUP),
            )
        }

    @staticmethod
    def strip_compositions(content: str) -> str:
        # Fast elimination of negative cases
        if COMPOSITION_NECESSITY not in content:
            return content

        return COMPOSITION_PATTERN.sub(repl=COMPOSITION_REPL, string=content)

    @staticmethod
    def lint_see_also_link_order(see_also_links: Optional[list['SeeAlsoLink']]):
        if see_also_links is None:
            return

        jyutping_list = [see_also_link.jyutping for see_also_link in see_also_links]
        content_list = [see_also_link.content for see_also_link in see_also_links]

        if len(set(jyutping_list)) < len(jyutping_list):
            raise LintException(f'duplicates amongst see also links {content_list}')

        if jyutping_list != sorted(jyutping_list):
            raise LintException(f'see also links {content_list} not in sorted order')


class LintException(Exception):
    message: str

    def __init__(self, message: str):
        self.message = message


class CmdSource:
    file_name: str
    content: str
    digest: str
    linter_digest: str
    todo_count: int
    entry_page: Optional['EntryPage']
    radical_page: Optional['RadicalPage']

    def __init__(self, file_name: str, content: str, digest: str, linter_digest: str):
        todo_count = content.count('TODO')

        try:
            CmdSource.lint_whitespace(content)
            CmdSource.lint_typography_quote(content)
            CmdSource.lint_unspaced_calendar_initialism(content)
            CmdSource.lint_italicised_abbreviation_dot(content)
            CmdSource.lint_cjk_compatibility_ideograph(content)
            CmdSource.lint_cjk_non_bmp_composition(content)
            CmdSource.lint_cjk_variation_selector(content)
            CmdSource.lint_insertion_deletion_context(content)
            CmdSource.lint_reduplicated_edit(content)
            CmdSource.lint_unicode_kangxi_radical(content)
            CmdSource.lint_williams_entering_tone(content)
            CmdSource.lint_williams_left_tone_position(content)
            CmdSource.lint_williams_right_tone_position(content)
            CmdSource.lint_williams_initial_aspirate(content)
            CmdSource.lint_williams_tone_45_aspirate(content)
            CmdSource.lint_williams_tone_6_aspirate(content)
            CmdSource.lint_williams_diphthong(content)
            CmdSource.lint_williams_nasal_apostrophe(content)
            CmdSource.lint_williams_apical_apostrophe(content)
            CmdSource.lint_jyutping_entering_tone(content)
            CmdSource.lint_jyutping_yod(content)
            CmdSource.lint_romanisation_character_consistency(content)
            CmdSource.lint_composition_component_beside(content)
        except LintException as lint_exception:
            print(f'Error in `{file_name}`: {lint_exception.message}', file=sys.stderr)
            sys.exit(1)

        if file_name.startswith('entries/') and not file_name.endswith('index.cmd'):
            entry_page = EntryPage(file_name, content)
        else:
            entry_page = None

        if file_name.startswith('radicals/') and not file_name.endswith('index.cmd'):
            radical_page = RadicalPage(file_name, content)
        else:
            radical_page = None

        self.file_name = file_name
        self.content = content
        self.digest = digest
        self.linter_digest = linter_digest
        self.todo_count = todo_count
        self.entry_page = entry_page
        self.radical_page = radical_page

    def index_self(self):
        if self.entry_page is not None:
            self.entry_page.index_self()

    def index_radicals(self, character_entries_from_radical_strokes: dict['RadicalStrokes', list['CharacterEntry']]):
        if self.radical_page is not None:
            self.radical_page.index(character_entries_from_radical_strokes)

    @staticmethod
    def lint_whitespace(content: str):
        # Fast elimination of negative cases
        if LINTING_TAB_NECESSITY not in content:
            return

        if context_match := LINTING_TAB_CONTEXT_PATTERN.search(string=content):
            context = context_match.group()
            raise LintException(f'tab character present in `{context}`')

    @staticmethod
    def lint_typography_quote(content: str):
        # Fast elimination of negative cases
        if not any(quote in content for quote in LINTING_NON_STRAIGHT_QUOTES):
            return

        if context_match := LINTING_NON_STRAIGHT_QUOTE_CONTEXT_PATTERN.search(string=content):
            context = context_match.group()
            quote = context_match.group(LINTING_NON_STRAIGHT_QUOTE_GROUP)
            raise LintException(f'non-straight quote `{quote}` present in `{context}`')

    @staticmethod
    def lint_unspaced_calendar_initialism(content: str):
        # Fast elimination of negative cases
        if not any(initialism in content for initialism in LINTING_UNSPACED_CALENDAR_INITIALISMS):
            return

        if context_match := LINTING_UNSPACED_CALENDAR_INITIALISMS_PATTERN.search(string=content):
            context = context_match.group()
            unspaced_initialism = context_match.group(LINTING_UNSPACED_CALENDAR_INITIALISM_GROUP)
            raise LintException(
                f'calendar initialism `{unspaced_initialism}` unspaced in `{context}` '
                f'(suppress with caret between initials if legitimate)'
            )

    @staticmethod
    def lint_italicised_abbreviation_dot(content: str):
        # Fast elimination of negative cases
        if not any(f'_{abbreviation}_' in content for abbreviation in LINTING_UNDOTTED_ABBREVIATIONS):
            return

        if context_match := LINTING_UNDOTTED_ABBREVIATIONS_PATTERN.search(string=content):
            context = context_match.group()
            undotted_abbreviation = context_match.group(LINTING_UNDOTTED_ABBREVIATION_GROUP)
            raise LintException(f'italicised abbreviation `{undotted_abbreviation}` undotted in `{context}`')

    @staticmethod
    def lint_cjk_compatibility_ideograph(content: str):
        # Fast elimination of negative cases
        if not LINTING_CJK_COMPATIBILITY_IDEOGRAPH_PATTERN.search(string=content):
            return

        if context_match := LINTING_CJK_COMPATIBILITY_IDEOGRAPH_CONTEXT_PATTERN.search(
            string=CmdIdioms.strip_scripts(content),
        ):
            context = context_match.group()
            character = context_match.group(LINTING_CJK_COMPATIBILITY_IDEOGRAPH_CONTEXT_CHARACTER_GROUP)
            raise LintException(f'compatibility ideograph `{character}` present in `{context}`')

    @staticmethod
    def lint_cjk_non_bmp_composition(content: str):
        non_exempt_content = LINTING_COMPOSITION_EXEMPT_PATTERN.sub(
            repl='',
            string=CmdIdioms.strip_scripts(content),
        )

        # Fast elimination of negative cases
        if not LINTING_COMPOSITION_PATTERN.search(string=non_exempt_content):
            return

        for context_match in LINTING_COMPOSITION_CONTEXT_PATTERN.finditer(string=non_exempt_content):
            context = context_match.group()
            character = context_match.group(LINTING_COMPOSITION_CONTEXT_CHARACTER_GROUP)

            if character in LINTING_COMPOSITION_WHITELISTED_PRIMITIVES:
                continue

            raise LintException(
                f'missing composition for non-BMP ideograph `{character}` in `{context}` '
                f'(suppress with at (in run) or caret (alone) after character if legitimate)'
            )

    @staticmethod
    def lint_cjk_variation_selector(content: str):
        # Fast elimination of negative cases
        if not LINTING_CJK_VARIANT_SELECTOR_PATTERN.search(string=content):
            return

        if context_match := LINTING_CJK_VARIANT_SELECTOR_CONTEXT_PATTERN.search(string=content):
            context = context_match.group()
            character = context_match.group(LINTING_CJK_VARIANT_SELECTOR_CONTEXT_CHARACTER_GROUP)
            raise LintException(f'variation selector present on `{character}` in `{context}`')

    @staticmethod
    def lint_insertion_deletion_context(content: str):
        # Fast elimination of negative cases (in `content`)
        if not any(marker in content for marker in LINTING_INSERTION_DELETION_MARKERS):
            return

        non_exempt_content = LINTING_INSERTION_DELETION_EXEMPT_PATTERN.sub(repl='', string=content)

        # Fast elimination of negative cases (in `non_exempt_content`)
        if not any(marker in non_exempt_content for marker in LINTING_INSERTION_DELETION_MARKERS):
            return

        if insertion_context_match := LINTING_INSERTION_CONTEXT_PATTERN.search(string=non_exempt_content):
            insertion_context = insertion_context_match.group()
            raise LintException(f'non-contextual insertion in `{insertion_context}`')

        if deletion_context_match := LINTING_DELETION_CONTEXT_PATTERN.search(string=non_exempt_content):
            deletion_context = deletion_context_match.group()
            raise LintException(f'non-contextual deletion in `{deletion_context}`')

    @staticmethod
    def lint_reduplicated_edit(content: str):
        if reduplicated_edit_match := LINTING_REDUPLICATED_EDIT_PATTERN.search(string=content):
            reduplicated_edit = reduplicated_edit_match.group()
            old_run = reduplicated_edit_match.group(LINTING_REDUPLICATED_EDIT_OLD_RUN_GROUP)
            new_run = reduplicated_edit_match.group(LINTING_REDUPLICATED_EDIT_NEW_RUN_GROUP)
            consolidated_edit = f'~~{old_run} {old_run}~~ ``{new_run} {new_run}``'
            raise LintException(
                f'reduplicated edit `{reduplicated_edit}` '
                f'should be consolidated as `{consolidated_edit}`'
            )

    @staticmethod
    def lint_unicode_kangxi_radical(content: str):
        # Fast elimination of negative cases
        if 'U+2F' not in content:
            return

        if radical_context_match := LINTING_RADICAL_CONTEXT_PATTERN.search(string=content):
            radical_context = radical_context_match.group()
            code_point = radical_context_match.group(LINTING_RADICAL_CONTEXT_CODE_POINT_GROUP)
            character = radical_context_match.group(LINTING_RADICAL_CONTEXT_CHARACTER_GROUP)

            if code_point != Utilities.unicode_code_point(character):
                raise LintException(f'radical `{code_point}` is not `{character}` in `{radical_context}`')

    @staticmethod
    def lint_williams_entering_tone(content: str):
        # Fast elimination of negative cases
        if not LINTING_BAD_ENTERING_TONE_PATTERN.search(string=content):
            return

        if run_match := LINTING_BAD_ENTERING_TONE_RUN_PATTERN.search(string=content):
            run = run_match.group()
            raise LintException(f'bad Williams entering tone in `{run}`')

    @staticmethod
    def lint_williams_left_tone_position(content: str):
        # Fast elimination of negative cases
        if not LINTING_BAD_WILLIAMS_LEFT_TONE_PATTERN.search(string=content):
            return

        if run_match := LINTING_BAD_WILLIAMS_LEFT_TONE_RUN_PATTERN.search(string=content):
            run = run_match.group()
            raise LintException(f'bad Williams left-tone position in `{run}`')

    @staticmethod
    def lint_williams_right_tone_position(content: str):
        if run_match := LINTING_BAD_WILLIAMS_RIGHT_TONE_RUN_PATTERN.search(string=content):
            run = run_match.group()
            raise LintException(f'bad Williams right-tone position in `{run}`')

    @staticmethod
    def lint_williams_initial_aspirate(content: str):
        if run_match := LINTING_WILLIAMS_INITIAL_ASPIRATE_PATTERN.search(string=CmdIdioms.strip_scripts(content)):
            run = run_match.group()
            two_characters_before = run_match.group(LINTING_WILLIAMS_INITIAL_ASPIRATE_TWO_CHARACTERS_BEFORE_GROUP)

            # Elimination of false positive cases
            if LINTING_WILLIAMS_INITIAL_ASPIRATE_FALSE_POSITIVE_PATTERN.fullmatch(string=two_characters_before):
                return

            raise LintException(f'bad Williams aspirate in `{run}` (suppress with caret before aspirate if legitimate)')

    @staticmethod
    def lint_williams_tone_45_aspirate(content: str):
        if run_match := LINTING_WILLIAMS_TONE_45_ASPIRATE_RUN_PATTERN.search(string=content):
            run = run_match.group()
            raise LintException(
                f'unaspirated Williams tone 4 or 5 in `{run}` (suppress with caret before initial if legitimate)'
            )

    @staticmethod
    def lint_williams_tone_6_aspirate(content: str):
        if run_match := LINTING_WILLIAMS_TONE_6_ASPIRATE_RUN_PATTERN.search(string=content):
            run = run_match.group()
            raise LintException(
                f'aspirated Williams tone 6 in `{run}` (suppress with caret after aspirate if legitimate)'
            )

    @staticmethod
    def lint_williams_diphthong(content: str):
        # Fast elimination of negative cases
        lowercase_content = content.lower()
        if not any(diphthong in lowercase_content for diphthong in LINTING_WILLIAMS_BAD_DIPHTHONGS):
            return

        if context_match := LINTING_WILLIAMS_BAD_DIPHTHONG_CONTEXT_PATTERN.search(string=content):
            context = context_match.group()
            diphthong = context_match.group(LINTING_WILLIAMS_BAD_DIPHTHONG_GROUP)
            raise LintException(f'bad Williams diphthong `{diphthong}` present in `{context}`')

    @staticmethod
    def lint_williams_nasal_apostrophe(content: str):
        # Fast elimination of negative cases
        lowercase_content = content.lower()
        if not any(bad_syllable in lowercase_content for bad_syllable in LINTING_WILLIAMS_BAD_NASAL_SYLLABLES):
            return

        if context_match := LINTING_WILLIAMS_BAD_NASAL_APOSTROPHE_CONTEXT_PATTERN.search(string=content):
            context = context_match.group()
            raise LintException(
                f'wrong-side Williams nasal apostrophe in `{context}` '
                f'(suppress with caret before apostrophe if legitimate)'
            )

    @staticmethod
    def lint_williams_apical_apostrophe(content: str):
        # Fast elimination of negative cases
        if not LINTING_WILLIAMS_BAD_APICAL_APOSTROPHE_PATTERN.search(string=content.lower()):
            return

        if run_match := LINTING_WILLIAMS_BAD_APICAL_APOSTROPHE_RUN_PATTERN.search(string=content):
            run = run_match.group()
            raise LintException(
                f'missing Williams apical apostrophe in `{run}` (suppress with caret after `sz` if legitimate)'
            )

    @staticmethod
    def lint_jyutping_entering_tone(content: str):
        if run_match := LINTING_UNALIASED_JYUTPING_ENTERING_TONE_RUN_PATTERN.search(string=content):
            run = run_match.group()
            raise LintException(f'unaliased entering tone number in Jyutping `{run}`')

    @staticmethod
    def lint_jyutping_yod(content: str):
        if run_match := LINTING_MISSPELT_JYUTPING_YOD_RUN_PATTERN.search(string=content):
            run = run_match.group()
            raise LintException(f'misspelt yod in Jyutping `{run}`')

    @staticmethod
    def lint_romanisation_character_consistency(content: str):
        for dual_romanisation_match in LINTING_DUAL_ROMANISATION_PATTERN.finditer(string=content):
            dual_romanisation = dual_romanisation_match.group()
            jyutping_caret = dual_romanisation_match.group(LINTING_DUAL_ROMANISATION_JYUTPING_CARET_GROUP)
            williams = dual_romanisation_match.group(LINTING_DUAL_ROMANISATION_WILLIAMS_GROUP).replace('-', ' ')
            jyutping = dual_romanisation_match.group(LINTING_DUAL_ROMANISATION_JYUTPING_GROUP).strip()
            character_content = dual_romanisation_match.group(LINTING_DUAL_ROMANISATION_CHARACTER_CONTENT_GROUP)
            character_caret = dual_romanisation_match.group(LINTING_DUAL_ROMANISATION_CHARACTER_CARET_GROUP)

            williams_list = williams.split()
            jyutping_list = jyutping.split()
            characters = CmdIdioms.strip_compositions(character_content)

            williams_count = len(williams_list)
            jyutping_count = len(jyutping_list)
            character_count = len(characters)

            dual_romanisation_reduced = WHITESPACE_RUN_PATTERN.sub(repl=' ', string=dual_romanisation)

            if character_count and not character_caret:
                if jyutping_count != character_count:
                    raise LintException(
                        f'inconsistent Jyutping count `{jyutping_count}` vs character count `{character_count}` '
                        f'in `{dual_romanisation_reduced}` '
                        f'(suppress with caret before closing bracket if characters are tone commentary)'
                    )

                for jyutping_, character_ in zip(jyutping_list, characters):
                    if jyutping_ == 'gam2' and character_ == '咁':
                        raise LintException('gam2 should be spelt 噉 (rather than 咁)')

                    if jyutping_ == 'gam3' and character_ == '噉':
                        raise LintException('gam3 should be spelt 咁 (rather than 噉)')

            if jyutping_caret:
                continue

            if williams_count == jyutping_count:
                if inconsistency := CmdSource.get_first_romanisation_inconsistency(williams_list, jyutping_list):
                    raise LintException(
                        f'inconsistent Williams `{inconsistency.williams}` '
                        f'vs Jyutping `{inconsistency.jyutping}` (expected {inconsistency.expected_jyutping_list}) '
                        f'in `{dual_romanisation_reduced}` '
                        f'(suppress with caret after opening bracket if not Jyutping or if legitimate)'
                    )

                continue

            edited_williams_list = DELETION_PATTERN.sub(repl='', string=williams).split()
            edited_williams_count = len(edited_williams_list)

            if edited_williams_count == jyutping_count:
                if inconsistency := CmdSource.get_first_romanisation_inconsistency(edited_williams_list, jyutping_list):
                    raise LintException(
                        f'inconsistent Williams {inconsistency.williams} '
                        f'vs Jyutping {inconsistency.jyutping} (expected {inconsistency.expected_jyutping_list}) '
                        f'in `{dual_romanisation_reduced}` '
                        f'(suppress with caret after opening bracket if not Jyutping or if legitimate)'
                    )

                continue

            if edited_williams_count != williams_count:
                edited_williams_parenthetical = f' (edited to `{edited_williams_count}`)'
            else:
                edited_williams_parenthetical = ''

            if not character_caret:
                raise LintException(
                    f'inconsistent Williams count `{williams_count}`{edited_williams_parenthetical} '
                    f'vs Jyutping count `{jyutping_count}` '
                    f'in `{dual_romanisation_reduced}` '
                    f'(suppress with caret before closing bracket if content is not Jyutping or if legitimate)'
                )

    @staticmethod
    def lint_composition_component_beside(content: str):
        # Fast elimination of negative cases
        if not LINTING_COMPONENT_BESIDE_PATTERN.search(string=content):
            return

        for context_match in LINTING_COMPONENT_BESIDE_CONTEXT_PATTERN.finditer(string=content):
            context = context_match.group()
            operator = context_match.group(LINTING_COMPONENT_BESIDE_OPERATOR_GROUP)
            component = context_match.group(LINTING_COMPONENT_BESIDE_COMPONENT_GROUP)
            component_beside = component.translate(str.maketrans(LINTING_COMPONENTS_NON_BESIDE,
                                                                 LINTING_COMPONENTS_BESIDE))

            if component == '糸':
                suppression_parenthetical = f' (suppress with at after `{operator}{component}` if legitimate)'
            else:
                suppression_parenthetical = ''

            raise LintException(
                f'compositional component `{component}` should be component-beside `{component_beside}` '
                f'in `{context}`'
                f'{suppression_parenthetical}'
            )

    @staticmethod
    def get_first_romanisation_inconsistency(williams_list: list[str],
                                             jyutping_list: list[str]) -> Optional['RomanisationComparison']:
        for williams, jyutping in zip(williams_list, jyutping_list):
            if not (romanisation_comparison := RomanisationComparison(williams, jyutping)).is_consistent:
                return romanisation_comparison

        return None


class RomanisationComparison:
    williams: str
    jyutping: str
    expected_jyutping_list: list[str]
    is_consistent: bool

    def __init__(self, williams: str, jyutping: str):
        expected_jyutping_list = RomanisationComparison.compute_expected_jyutping_list(williams)

        if changed_match := READING_VARIATION_CHANGED_PATTERN.fullmatch(string=jyutping):
            unchanged_jyutping = changed_match.group(READING_VARIATION_CHANGED_UNCHANGED_JYUTPING_GROUP)
            changed_tone = changed_match.group(READING_VARIATION_CHANGED_TONE_GROUP)
            effective_jyutping = unchanged_jyutping[:-1] + changed_tone
        else:
            unchanged_jyutping = jyutping
            effective_jyutping = None

        is_consistent = unchanged_jyutping in expected_jyutping_list or effective_jyutping in expected_jyutping_list

        self.williams = williams
        self.jyutping = jyutping
        self.expected_jyutping_list = expected_jyutping_list
        self.is_consistent = is_consistent

    @staticmethod
    @functools.lru_cache(maxsize=None)
    def compute_expected_jyutping_list(williams: str) -> list[str]:
        williams_toneless = UNWANTED_FOR_WILLIAMS_TONELESS_PATTERN.sub(repl='', string=williams.lower())
        williams_tone_number = UNWANTED_FOR_WILLIAMS_TONE_NUMBER_PATTERN.sub(
            repl='',
            string=DELETION_PATTERN.sub(repl='', string=williams),
        )

        expected_jyutping_toneless_list = TONELESS_JYUTPING_LIST_FROM_WILLIAMS.get(williams_toneless, [])
        expected_jyutping_tone_number = williams_tone_number.translate(str.maketrans('789', '136'))

        return [
            expected_jyutping_toneless + expected_jyutping_tone_number
            for expected_jyutping_toneless in expected_jyutping_toneless_list
        ]


class EntryPage:
    file_name: str
    content: str
    is_done: bool
    page_title: str
    page_heading: 'PageHeading'
    page_entry: 'PageEntry'
    tone_navigator: 'ToneNavigator'
    tone_headings: list['ToneHeading']
    character_navigators: list['CharacterNavigator']
    character_entries: list['CharacterEntry']

    def __init__(self, file_name: str, content: str):
        is_done = '(Work in progress)' not in content

        try:
            page_title = EntryPage.extract_page_title(content)
            page_heading = PageHeading(content, file_name, page_title)
            page_entry = PageEntry(content, page_heading.jyutping)
            tone_navigator = ToneNavigator(content)
            tone_headings = EntryPage.extract_tone_headings(content, page_heading.jyutping)
            character_navigators = EntryPage.extract_character_navigators(content)
            character_entries = EntryPage.extract_character_entries(content, page_heading.jyutping)

            EntryPage.lint_tone_heading_order(tone_headings)
            EntryPage.lint_character_entry_order(character_entries)

            EntryPage.lint_page_heading_against_page_entry(page_heading, page_entry)
            EntryPage.lint_page_heading_against_tone_headings(page_heading, tone_headings)
            EntryPage.lint_tone_headings_against_character_navigators(tone_headings, character_navigators)
            EntryPage.lint_tone_headings_against_character_entries(tone_headings, character_entries, is_done)
        except LintException as lint_exception:
            print(f'Error in `{file_name}`: {lint_exception.message}', file=sys.stderr)
            sys.exit(1)

        self.file_name = file_name
        self.content = content
        self.is_done = is_done
        self.page_title = page_title
        self.page_heading = page_heading
        self.page_entry = page_entry
        self.tone_navigator = tone_navigator
        self.tone_headings = tone_headings
        self.character_navigators = character_navigators
        self.character_entries = character_entries

    def index_self(self):
        new_content = content = self.content
        new_content = self._replace_tone_navigator(new_content)
        new_content = self._replace_character_navigators(new_content)

        if new_content == content:
            return

        with open(self.file_name, 'w', encoding='utf-8') as cmd_file:
            cmd_file.write(new_content)

        self.content = new_content

    def _replace_tone_navigator(self, content: str) -> str:
        if self.tone_navigator.content is None:
            return content

        tone_navigator_content_expected = Utilities.nested_newline_join([
            '<## tones ##>',
            '<nav class="sideways">',
            '=={.modern}',
            [
                f'- [{tone_heading.jyutping}](#{tone_heading.tone_number})'
                for tone_heading in self.tone_headings
            ],
            '==',
            '</nav>',
            '<## /tones ##>',
        ])

        return content.replace(self.tone_navigator.content, tone_navigator_content_expected)

    def _replace_character_navigators(self, content: str) -> str:
        new_content = content

        character_entries_from_tone_number = Utilities.collate_firsts_by_second(
            (character_entry, character_entry.tone_number)
            for character_entry in self.character_entries
        )

        for character_navigator in self.character_navigators:
            tone_number = character_navigator.tone_number
            character_navigator_content_expected = Utilities.nested_newline_join([
                f'<## tone-{tone_number}-characters ##>',
                '<nav class="sideways characters">',
                '=={.modern}',
                [
                    (
                        f'- {character_entry.same_page_link()}' if character_entry.is_canonical
                        else f'- ({character_entry.same_page_link()})'
                    )
                    for character_entry in character_entries_from_tone_number.get(tone_number, [])
                ],
                '==',
                '</nav>',
                f'<## /tone-{tone_number}-characters ##>',
            ])

            new_content = new_content.replace(character_navigator.content, character_navigator_content_expected)

        return new_content

    @staticmethod
    def extract_page_title(page_content: str) -> str:
        if not (match := ENTRY_PAGE_TITLE_PATTERN.search(string=page_content)):
            raise LintException('page title not found')

        return match.group(ENTRY_PAGE_TITLE_GROUP)

    @staticmethod
    def extract_tone_headings(page_content: str, page_heading_jyutping: str) -> list['ToneHeading']:
        return [
            ToneHeading(content, tone_number, williams_run, jyutping, chinese, page_heading_jyutping)
            for match in TONE_HEADING_PATTERN.finditer(string=page_content)
            if (
                content := match.group(),
                tone_number := match.group(TONE_HEADING_TONE_NUMBER_GROUP),
                williams_run := match.group(TONE_HEADING_WILLIAMS_RUN_GROUP),
                jyutping := match.group(TONE_HEADING_JYUTPING_GROUP),
                chinese := match.group(TONE_HEADING_CHINESE_GROUP),
            )
        ]

    @staticmethod
    def extract_character_navigators(page_content: str) -> list['CharacterNavigator']:
        return [
            CharacterNavigator(content, tone_number)
            for match in CHARACTER_NAVIGATOR_PATTERN.finditer(string=page_content)
            if (
                content := match.group(),
                tone_number := match.group(CHARACTER_NAVIGATOR_TONE_NUMBER_GROUP),
            )
        ]

    @staticmethod
    def extract_character_entries(page_content: str, page_heading_jyutping: str) -> list['CharacterEntry']:
        return [
            CharacterEntry(heading_content, addition, character_run, tone_number, williams_run, jyutping, non_canonical,
                           hint, entry_content, page_heading_jyutping)
            for match in CHARACTER_ENTRY_PATTERN.finditer(string=page_content)
            if (
                heading_content := match.group(CHARACTER_ENTRY_HEADING_CONTENT_GROUP),
                addition := match.group(CHARACTER_ENTRY_ADDITION_GROUP),
                character_run := match.group(CHARACTER_ENTRY_CHARACTER_RUN_GROUP),
                tone_number := match.group(CHARACTER_ENTRY_TONE_NUMBER_GROUP),
                williams_run := match.group(CHARACTER_ENTRY_WILLIAMS_RUN_GROUP),
                jyutping := match.group(CHARACTER_ENTRY_JYUTPING_GROUP),
                non_canonical := match.group(CHARACTER_ENTRY_NON_CANONICAL_GROUP),
                hint := match.group(CHARACTER_ENTRY_HINT_GROUP),
                entry_content := match.group(CHARACTER_ENTRY_CONTENT_GROUP),
            )
        ]

    @staticmethod
    def lint_tone_heading_order(tone_headings: list['ToneHeading']):
        tone_heading_numbers = [tone_heading.tone_number for tone_heading in tone_headings]
        if tone_heading_numbers != sorted(tone_heading_numbers):
            raise LintException(f'tone headings {tone_heading_numbers} not in sorted order')

    @staticmethod
    def lint_character_entry_order(character_entries: list['CharacterEntry']):
        characters = ''.join(character_entry.character for character_entry in character_entries)
        sorted_characters = ''.join(character_entry.character for character_entry in sorted(character_entries))
        if characters != sorted_characters:
            raise LintException(f'character entries {characters} not in sorted order (expected {sorted_characters})')

    @staticmethod
    def lint_page_heading_against_page_entry(page_heading: 'PageHeading', page_entry: 'PageEntry'):
        if page_entry.wh_williams_list is None:
            return

        if page_heading.williams_list != page_entry.wh_williams_list:
            raise LintException(
                f'inconsistent page heading Williams list {page_heading.williams_list} '
                f'vs page entry Williams list {page_entry.wh_williams_list}'
            )

    @staticmethod
    def lint_page_heading_against_tone_headings(page_heading: 'PageHeading', tone_headings: list['ToneHeading']):
        if not tone_headings:
            return

        page_heading_williams_set = set(page_heading.williams_list)
        tone_heading_williams_set = set(
            LINTING_BACKTICKED_WILLIAMS_TONE_PATTERN.sub(repl='', string=williams)
            for tone_heading in tone_headings
            for williams in tone_heading.williams_list
        )
        tone_heading_williams_set_supplemented = {*page_heading_williams_set, *tone_heading_williams_set}
        tone_heading_williams_set_redundant = set(
            f'``{williams}``'  # insertion is redundant if non-insertion is also present
            for williams in tone_heading_williams_set_supplemented
            if not INSERTION_PATTERN.fullmatch(string=williams)
        )
        page_heading_williams_set_expected = (
            tone_heading_williams_set_supplemented  # need supplemented for WH implied headings
            .difference(tone_heading_williams_set_redundant)
        )

        if page_heading_williams_set != page_heading_williams_set_expected:
            raise LintException(
                f'inconsistent page heading Williams set {page_heading_williams_set} '
                f'vs tone heading Williams set {tone_heading_williams_set} + {page_heading_williams_set} '
                f'≡ {page_heading_williams_set_expected} (modulo redundant insertion)'
            )

    @staticmethod
    def lint_tone_headings_against_character_navigators(tone_headings: list['ToneHeading'],
                                                        character_navigators: list['CharacterNavigator']):
        tone_heading_tone_numbers = [
            tone_heading.tone_number
            for tone_heading in tone_headings
        ]
        character_navigator_tone_numbers = [
            character_navigator.tone_number
            for character_navigator in character_navigators
        ]

        if tone_heading_tone_numbers != character_navigator_tone_numbers:
            raise LintException(
                f'inconsistent tone heading tone numbers `{tone_heading_tone_numbers}` '
                f'vs character navigator tone numbers `{character_navigator_tone_numbers}`'
            )

    @staticmethod
    def lint_tone_headings_against_character_entries(tone_headings: list['ToneHeading'],
                                                     character_entries: list['CharacterEntry'], is_done: bool):
        if not is_done:
            return

        for tone_heading in tone_headings:
            tone_heading_williams_set = set(tone_heading.williams_list)
            character_entry_williams_set = set(
                (f'``{williams}``' if character_entry.is_added else williams).replace('^', '')
                for character_entry in character_entries
                if character_entry.tone_number == tone_heading.tone_number
                for williams in character_entry.williams_list
            )
            character_entry_williams_set_redundant = set(
                f'``{williams}``'  # insertion is redundant if non-insertion is also present
                for williams in character_entry_williams_set
                if not INSERTION_PATTERN.fullmatch(string=williams)
            )
            tone_heading_williams_set_expected = (
                character_entry_williams_set
                .difference(character_entry_williams_set_redundant)
            )

            if tone_heading_williams_set != tone_heading_williams_set_expected:
                raise LintException(
                    f'inconsistent tone heading Williams set {tone_heading_williams_set} '
                    f'vs character entry Williams set {character_entry_williams_set} '
                    f'≡ {tone_heading_williams_set_expected} (modulo redundant insertion)'
                )


class RadicalPage:
    file_name: str
    content: str

    def __init__(self, file_name: str, content: str):
        self.file_name = file_name
        self.content = content

    def index(self, character_entries_from_radical_strokes: dict['RadicalStrokes', list['CharacterEntry']]):
        new_content = self.content
        new_content = self._replace_radical_tables(new_content, character_entries_from_radical_strokes)

        with open(self.file_name, 'w', encoding='utf-8') as cmd_file:
            cmd_file.write(new_content)

        self.content = new_content

    @staticmethod
    def _replace_radical_tables(content: str,
                                character_entries_from_radical_strokes: dict['RadicalStrokes', list['CharacterEntry']]
                                ) -> str:
        radical_strokes_list_from_radical = Utilities.collate_firsts_by_second(
            (radical_strokes, radical_strokes.radical)
            for radical_strokes in character_entries_from_radical_strokes.keys()
        )

        def replacement_function(match: re.Match[str]) -> str:
            radical = match.group(RADICAL_TABLE_RADICAL_GROUP)
            radical_strokes_list = radical_strokes_list_from_radical.get(radical, [])
            character_entries_from_stroke_count = {
                radical_strokes.stroke_count: character_entries_from_radical_strokes[radical_strokes]
                for radical_strokes in sorted(radical_strokes_list)
            }

            return Utilities.nested_newline_join([
                f"<## radical-{radical}-characters ##>",
                f"||||{{.wide}}",
                f"''{{.modern}}",
                f"|^",
                f"  //",
                f"    ; Residual strokes",
                f"    ; Character entry links",
                f"|:",
                [
                    [
                        f'  //',
                        f'    , {stroke_count}',
                        f'    ,',
                        f'      <nav class="sideways">',
                        f'      ==',
                        [
                            f'      - {link_sequence_content}'
                            for character_entries in character_entries_from_character.values()
                            if (
                                link_sequence_content := ', '.join(
                                    (
                                        character_entry.universal_link() if character_entry.is_canonical
                                        else f'({character_entry.universal_link()})'
                                    )
                                    for character_entry in character_entries
                                ),
                            )
                        ],
                        f'      ==',
                        f'      </nav>',
                    ]
                    for stroke_count, character_entries in character_entries_from_stroke_count.items()
                    if (
                        character_entries_from_character := Utilities.collate_firsts_by_second(
                            (character_entry, character_entry.character)
                            for character_entry in character_entries
                        ),
                    )
                ],
                f"''",
                f"||||",
                f"<## /radical-{radical}-characters ##>",
            ])

        return RADICAL_TABLE_PATTERN.sub(repl=replacement_function, string=content)


class PageHeading:
    content: str
    williams_list: list[str]
    jyutping: str

    def __init__(self, page_content: str, file_name: str, page_title: str):
        if not (match := PAGE_HEADING_PATTERN.search(string=page_content)):
            raise LintException('page heading `#{.williams} ...` not found')

        content = match.group()
        williams_run = match.group(PAGE_HEADING_WILLIAMS_RUN_GROUP)
        jyutping = match.group(PAGE_HEADING_JYUTPING_GROUP)

        if file_name != f'entries/{jyutping}.cmd':
            raise LintException(f'inconsistent page heading Jyutping `{jyutping}` vs file name `{file_name}`')

        if page_title != jyutping:
            raise LintException(f'inconsistent page heading Jyutping `{jyutping}` vs page title `{page_title}`')

        williams_list = [
            williams.replace('.', '')
            for williams in williams_run.split()
        ]

        self.content = content
        self.williams_list = williams_list
        self.jyutping = jyutping


class PageEntry:
    content_from_key: Optional[dict[str, str]]
    wh_williams_list: Optional[list[str]]
    wp_williams_list: Optional[list[str]]
    mp_jyutping_list: Optional[list[str]]
    see_also_links: Optional[list['SeeAlsoLink']]

    def __init__(self, page_content: str, page_heading_jyutping: str):
        if match := PAGE_ENTRY_PATTERN.search(string=page_content):
            content = match.group(PAGE_ENTRY_CONTENT_GROUP)
            content_from_key = CmdIdioms.parse_entry_items(content)

            PageEntry.lint_keys(content_from_key)
            PageEntry.lint_wh_contextual_non_insertion(content_from_key['WH'])

            wh_williams_list = PageEntry.extract_williams_heading_list(content_from_key['WH'])
            wp_williams_list = PageEntry.extract_williams_heading_list(content_from_key['WP'])
            mp_jyutping_list = PageEntry.extract_jyutping_heading_list(content_from_key['MP'])
            see_also_links = PageEntry.extract_see_also_links(content_from_key.get('S'))

            PageEntry.lint_williams_heading_lists(wh_williams_list, wp_williams_list)
            PageEntry.lint_page_heading_against_mp(page_heading_jyutping, mp_jyutping_list)
            CmdIdioms.lint_see_also_link_order(see_also_links)
        else:
            content_from_key = None
            wh_williams_list = None
            wp_williams_list = None
            mp_jyutping_list = None
            see_also_links = None

        self.content_from_key = content_from_key
        self.wh_williams_list = wh_williams_list
        self.wp_williams_list = wp_williams_list
        self.mp_jyutping_list = mp_jyutping_list
        self.see_also_links = see_also_links

    @staticmethod
    def lint_keys(content_from_key: dict[str, str]):
        keys = ''.join(f'{key} ' for key in content_from_key)

        if not PAGE_ENTRY_KEYS_PATTERN.fullmatch(string=keys):
            raise LintException(f'page entry keys `{keys}` do not match pattern `{PAGE_ENTRY_KEYS_PATTERN_READABLE}`')

    @staticmethod
    def lint_wh_contextual_non_insertion(content: str):
        if '[[...]]' in content:
            raise LintException('contextual non-insertion `[[...]]` in WH')

        if '[[Not present]]' in content:
            raise LintException(
                'contextual non-insertion `[[Not present]]` in WH '
                '(change to insertion with caret before closing square brackets)'
            )

    @staticmethod
    def lint_williams_heading_lists(wh_williams_list: list[str], wp_williams_list: list[str]):
        if wh_williams_list != wp_williams_list:
            raise LintException(
                f'inconsistent WH Williams list `{wh_williams_list}` vs WP Williams list `{wp_williams_list}`'
            )

    @staticmethod
    def lint_page_heading_against_mp(page_heading_jyutping: str, mp_jyutping_list: list[str]):
        if not mp_jyutping_list:
            raise LintException('MP contains no Jyutping items')

        if (mp_jyutping_first := mp_jyutping_list[0]) != page_heading_jyutping:
            raise LintException(
                f'first MP jyutping item `{mp_jyutping_first}` is not page heading Jyutping `{page_heading_jyutping}`'
            )

    @staticmethod
    def extract_williams_heading_list(content: str) -> list[str]:
        return [
            williams_run.replace('.', '')
            for match in PAGE_ENTRY_WILLIAMS_HEADING_ITEM_PATTERN.finditer(string=content)
            if (
                williams_run := match.group(PAGE_ENTRY_WILLIAMS_HEADING_RUN_GROUP),
            )
        ]

    @staticmethod
    def extract_jyutping_heading_list(content: str) -> list[str]:
        return [
            jyutping
            for match in PAGE_ENTRY_JYUTPING_HEADING_ITEM_PATTERN.finditer(string=content)
            if (
                jyutping := match.group(PAGE_ENTRY_JYUTPING_HEADING_JYUTPING_GROUP),
            )
        ]

    @staticmethod
    def extract_see_also_links(content: Optional[str]) -> Optional[list['SeeAlsoLink']]:
        if content is None:
            return None

        return [
            SeeAlsoLink(content, jyutping, character_content='', is_canonical=True)
            for match in PAGE_ENTRY_SEE_ALSO_ITEM_PATTERN.finditer(string=content)
            if (
                content := match.group(PAGE_ENTRY_SEE_ALSO_CONTENT_GROUP),
                jyutping := match.group(PAGE_ENTRY_SEE_ALSO_JYUTPING_GROUP),
            )
        ]


class ToneNavigator:
    content: Optional[str]

    def __init__(self, page_content: str):
        if match := TONE_NAVIGATOR_PATTERN.search(string=page_content):
            content = match.group()
        else:
            content = None

        self.content = content


class ToneHeading:
    content: str
    tone_number: str
    williams_list: list[str]
    jyutping: str
    chinese: str

    def __init__(self, content: str, tone_number: str, williams_run: str, jyutping: str, chinese: str,
                 page_heading_jyutping: str):
        if f'{page_heading_jyutping}{tone_number}' != jyutping:
            raise LintException(
                f'inconsistent page heading Jyutping `{page_heading_jyutping}` and tone number `{tone_number}` '
                f'vs Jyutping `{jyutping}` in tone heading `{content}`'
            )

        williams_tones = set(WILLIAMS_TONE_PATTERN.findall(string=williams_run))

        if len(williams_tones) != 1:
            raise LintException(f'non-sole Williams tones `{williams_tones}` found in tone heading `{content}`')

        williams_tone = williams_tones.pop()
        williams_tone_number = ROUND_BRACKETS_PATTERN.sub(repl='', string=williams_tone)
        williams_tone_index = int(williams_tone_number) - 1

        if CANTONESE_TONES_CHINESE[williams_tone_index] != chinese:
            raise LintException(f'Williams tone `{williams_tone}` is not `{chinese}` in tone heading `{content}`')

        jyutping_is_entering = jyutping[-2] in 'ptk'
        jyutping_tone_number = jyutping[-1]
        jyutping_proper_tone_number = (
            jyutping_tone_number.translate(str.maketrans('136', '789')) if jyutping_is_entering
            else jyutping_tone_number
        )
        jyutping_tone_index = int(jyutping_proper_tone_number) - 1

        if CANTONESE_TONES_CHINESE[jyutping_tone_index] != chinese:
            raise LintException(f'Jyutping `{jyutping}` is not `{chinese}` in tone heading `{content}`')

        williams_list = [
            FULL_STOP_OR_CARET_PATTERN.sub(repl='', string=williams)
            for williams in williams_run.split()
        ]

        self.content = content
        self.tone_number = tone_number
        self.williams_list = williams_list
        self.jyutping = jyutping
        self.chinese = chinese


class CharacterNavigator:
    content: str
    tone_number: str

    def __init__(self, content: str, tone_number: str):
        self.content = content
        self.tone_number = tone_number


class CharacterEntry:
    heading_content: str
    is_canonical: bool
    is_added: bool
    character: str
    composition: Optional[str]
    tone_number: str
    williams_list: list[str]
    jyutping: str
    content_from_key: dict[str, str]
    radical_strokes_list: list['RadicalStrokes']
    unicode_code_point: str
    h_content: Optional[str]
    f_content: str
    w_content: str
    p_content: Optional[str]
    e_content: Optional[str]
    alternative_forms: Optional[list['AlternativeForm']]
    reading_variations: Optional[list['ReadingVariation']]
    williams_locators: list['WilliamsLocator']
    literary_renderings: Optional[list['LiteraryRendering']]
    cantonese_entries: Optional[list['CantoneseEntry']]
    see_also_links: Optional[list['SeeAlsoLink']]

    def __init__(self, heading_content: str, addition: str, character_run: str, tone_number: str, williams_run: str,
                 jyutping: str, non_canonical: str, hint: str, entry_content: str, page_heading_jyutping: str):
        is_canonical = not non_canonical
        is_added = bool(addition)

        reduced_character_run = REDUCED_CHARACTER_RUN_PATTERN.sub(
            repl=REDUCED_CHARACTER_RUN_REPL,
            string=character_run,
        )

        if composition_match := COMPOSITION_PATTERN.fullmatch(string=reduced_character_run):
            character = composition_match.group(COMPOSITION_CHARACTER_GROUP)
            composition = composition_match.group(COMPOSITION_GROUP)
        elif len(reduced_character_run) == 1:
            character = reduced_character_run
            composition = None
        else:
            raise LintException(
                f'invalid character run `{character_run}` in heading `{heading_content}`'
            )

        if f'{page_heading_jyutping}{tone_number}' != jyutping:
            raise LintException(
                f'inconsistent page heading Jyutping `{page_heading_jyutping}` and tone number `{tone_number}` '
                f'vs Jyutping `{jyutping}` in heading `{heading_content}`'
            )

        reduced_williams_run = DELETION_PATTERN.sub(repl='', string=williams_run)
        williams_tones = set(WILLIAMS_TONE_PATTERN.findall(string=reduced_williams_run))

        if len(williams_tones) != 1:
            raise LintException(
                f'non-sole Williams tones `{williams_tones}` found in heading `{heading_content}`'
            )

        williams_tone = williams_tones.pop()
        williams_tone_number = ROUND_BRACKETS_PATTERN.sub(repl='', string=williams_tone)

        jyutping_is_entering = jyutping[-2] in 'ptk'
        jyutping_proper_tone_number = (
            tone_number.translate(str.maketrans('136', '789')) if jyutping_is_entering
            else tone_number
        )

        if williams_tone_number != jyutping_proper_tone_number:
            raise LintException(f'inconsistent Williams tone `{williams_tone}` vs Jyutping `{jyutping}`')

        williams_list = reduced_williams_run.replace('_', '').split()

        content_from_key = CmdIdioms.parse_entry_items(entry_content)

        CharacterEntry.lint_romanisation_consistency(williams_list, jyutping, heading_content)
        CharacterEntry.lint_vigilance_hint(character, hint, heading_content)
        CharacterEntry.lint_keys(content_from_key, heading_content)

        radical_strokes_list = CharacterEntry.extract_radical_strokes_list(content_from_key['R'])
        unicode_code_point = CharacterEntry.extract_unicode_code_point(content_from_key['U'])
        h_content = content_from_key.get('H')
        t_content = content_from_key.get('T')
        f_content = content_from_key['F']
        w_content = content_from_key['W']
        p_content = content_from_key.get('P')
        l_content = content_from_key.get('L')
        e_content = content_from_key.get('E')
        alternative_forms = CharacterEntry.extract_alternative_forms(content_from_key.get('A'), jyutping)
        reading_attestations = CharacterEntry.extract_reading_variations(t_content)
        etymological_equivalents = CharacterEntry.extract_etymological_equivalents(t_content, jyutping)
        reading_variations = CharacterEntry.extract_reading_variations(content_from_key.get('V'))
        williams_locators = CharacterEntry.extract_williams_locators(w_content)
        literary_renderings = CharacterEntry.extract_literary_renderings(l_content, character, page_heading_jyutping)
        cantonese_entries = CharacterEntry.extract_cantonese_entries(e_content, page_heading_jyutping)
        see_also_links = CharacterEntry.extract_see_also_links(content_from_key.get('S'))

        CharacterEntry.lint_character_against_unicode_code_point(character, unicode_code_point)
        CharacterEntry.lint_residual_stroke_count_consistency(radical_strokes_list, h_content, heading_content)
        CharacterEntry.lint_reading_attestation_presence(is_canonical, t_content, heading_content)
        CharacterEntry.lint_consecutive_lists(w_content, heading_content)
        CharacterEntry.lint_williams_ellipsis_item_punctuation(w_content)
        CharacterEntry.lint_williams_romanisation_punctuation(w_content)
        CharacterEntry.lint_annotation_headword(character, w_content)
        CharacterEntry.lint_literary_rendering_senses(l_content)
        CharacterEntry.lint_character_jyutping_consistency(e_content)

        CharacterEntry.lint_canonicality(is_canonical, w_content, p_content, e_content, heading_content)
        CharacterEntry.lint_additionality(is_canonical, is_added, character_run, williams_run, character,
                                          williams_locators, w_content, heading_content)
        CharacterEntry.lint_fan_wan_same_romanisation(williams_run, f_content, heading_content)
        CharacterEntry.lint_reading_attestation_consistency(jyutping, t_content, reading_attestations, heading_content)

        CharacterEntry.lint_reading_variation_order(reading_variations)
        CharacterEntry.lint_literary_rendering_order(literary_renderings)
        CharacterEntry.lint_cantonese_entry_order(cantonese_entries)
        CmdIdioms.lint_see_also_link_order(see_also_links)

        self.heading_content = heading_content
        self.is_canonical = is_canonical
        self.is_added = is_added
        self.character = character
        self.composition = composition
        self.tone_number = tone_number
        self.williams_list = williams_list
        self.jyutping = jyutping
        self.content_from_key = content_from_key
        self.radical_strokes_list = radical_strokes_list
        self.unicode_code_point = unicode_code_point
        self.h_content = h_content
        self.t_content = t_content
        self.f_content = f_content
        self.w_content = w_content
        self.p_content = p_content
        self.alternative_forms = alternative_forms
        self.etymological_equivalents = etymological_equivalents
        self.reading_variations = reading_variations
        self.williams_locators = williams_locators
        self.literary_renderings = literary_renderings
        self.cantonese_entries = cantonese_entries
        self.see_also_links = see_also_links

    def __lt__(self, other):
        return self.sorting_rank() < other.sorting_rank()

    def __str__(self):
        return self.heading_content

    def sorting_rank(self) -> tuple[str, str, int, bool, str]:
        return (
            self.jyutping,
            self.radical_strokes_list[0].radical,
            self.radical_strokes_list[0].stroke_count,
            not (0x4E00 <= ord(self.character) <= 0x9FFF),  # whether character is an extension ideograph
            self.character,
        )

    def composed_character(self) -> str:
        if self.composition is None:
            return self.character

        return f'{{{self.character}={self.composition}}}'

    def same_page_link(self) -> str:
        return f'${self.composed_character()}{self.tone_number}'

    def universal_link(self) -> str:
        return f'${self.composed_character()}{self.jyutping}'

    def entry_content(self) -> str:
        if not self.p_content:
            return self.w_content

        return '\n'.join([self.w_content, self.p_content])

    def indexing_williams(self) -> str:
        return ' '.join([
            williams.lower().replace('``', '')
            for williams in self.williams_list
        ])

    def indexing_text(self) -> str:
        return ' '.join(
            text
            for key, content in self.content_from_key.items()
            if key not in 'RS'
            if content
            if (text := CharacterEntry.extract_indexing_text(content))
        )

    @staticmethod
    def lint_romanisation_consistency(williams_list: list[str], jyutping: str, heading_content: str):
        jyutping_list = [jyutping for _ in williams_list]

        if inconsistency := CmdSource.get_first_romanisation_inconsistency(williams_list, jyutping_list):
            raise LintException(
                f'inconsistent Williams `{inconsistency.williams}` '
                f'vs Jyutping `{inconsistency.jyutping}` (expected {inconsistency.expected_jyutping_list}) '
                f'under `{heading_content}`'
            )

    @staticmethod
    def lint_vigilance_hint(character: str, hint: str, heading_content: str):
        expected_run = ''.join(
            vigilance
            for vigilance, characters in CHARACTERS_FROM_VIGILANCE.items()
            if character in characters
        )
        if expected_run:
            if hint.rstrip() != (expected_hint := f'  <# vigilance: {expected_run} #>'):
                raise LintException(
                    f'missing hint line `{expected_hint}` after opening delimiter under `{heading_content}`'
                )
        else:
            if hint != '':
                raise LintException(
                    f'unexpected hint line `{hint}` after opening delimiter under `{heading_content}`'
                )

    @staticmethod
    def lint_keys(content_from_key: dict[str, str], heading_content: str):
        keys = ''.join(f'{key} ' for key in content_from_key)

        if not CHARACTER_ENTRY_KEYS_PATTERN.fullmatch(string=keys):
            raise LintException(
                f'character entry keys `{keys}` do not match pattern `{CHARACTER_ENTRY_KEYS_PATTERN_READABLE}` '
                f'under `{heading_content}`'
            )

    @staticmethod
    def lint_character_against_unicode_code_point(character: str, unicode_code_point: str):
        if Utilities.unicode_code_point(character) != unicode_code_point:
            raise LintException(f'character `{character}` is not `{unicode_code_point}`')

    @staticmethod
    def lint_residual_stroke_count_consistency(radical_strokes_list: list['RadicalStrokes'], h_content: Optional[str],
                                               heading_content: str):
        if h_content is None:
            return

        counts = set(radical_strokes.stroke_count for radical_strokes in radical_strokes_list)

        for match in LINTING_RESIDUAL_STROKES_ASSUMED_PATTERN.finditer(string=h_content):
            assumed_context = match.group()
            assumed_count = int(match.group(LINTING_RESIDUAL_STROKES_ASSUMED_COUNT_GROUP))
            if assumed_count not in counts:
                raise LintException(
                    f'`{assumed_context}` inconsistent with residual stroke count of {counts} '
                    f'under `{heading_content}`'
                )

    @staticmethod
    def lint_reading_attestation_presence(is_canonical: bool, t_content: Optional[str], heading_content: str):
        if is_canonical:
            if not t_content:
                raise LintException(
                    f'missing reading attestation under canonical entry `{heading_content}` '
                    f'(use `[[Not applicable]]` for non-literary characters)'
                )
        else:
            if t_content is not None:
                raise LintException(
                    f'unexpected reading attestation under non-canonical entry `{heading_content}`'
                )

    @staticmethod
    def lint_consecutive_lists(content: str, heading_content: str):
        if LINTING_CONSECUTIVE_LISTS_PATTERN.search(string=content):
            raise LintException(
                f'consecutive lists under `{heading_content}` '
                f'(suppress with intervening caret plus backslash if legitimate)'
            )

    @staticmethod
    def lint_williams_ellipsis_item_punctuation(content: str):
        if LINTING_UNPUNCTUATED_ELLIPSIS_ITEM_PATTERN.search(string=content):
            raise LintException(
                f'unpunctuated ellipsis item `{LINTING_ELLIPSIS_ITEM}` '
                f'(suppress with caret after closing square brackets if legitimate)'
            )

    @staticmethod
    def lint_williams_romanisation_punctuation(content: str):
        if unwanted_comma_match := LINTING_WILLIAMS_UNWANTED_COMMA_PATTERN.search(string=content):
            unwanted_comma_context = unwanted_comma_match.group()
            unwanted_comma_context_reduced = WHITESPACE_RUN_PATTERN.sub(repl=' ', string=unwanted_comma_context)
            raise LintException(
                f'comma after supplied Jyutping for Williams right-tone or nasal apostrophe '
                f'in `{unwanted_comma_context_reduced}` '
                f'(suppress with caret before comma if legitimate)'
            )

        if missing_comma_match := LINTING_WILLIAMS_MISSING_COMMA_PATTERN.search(string=content):
            missing_comma_context = missing_comma_match.group()
            missing_comma_context_reduced = WHITESPACE_RUN_PATTERN.sub(repl=' ', string=missing_comma_context.strip())
            raise LintException(
                f'missing comma after supplied Jyutping for Williams left-tone in `{missing_comma_context_reduced}` '
                f'(suppress with caret after closing square brackets if legitimate)'
            )

        if unitalicised_semicolon_match := LINTING_WILLIAMS_UNITALICISED_SEMICOLON_PATTERN.search(string=content):
            unitalicised_semicolon_context = unitalicised_semicolon_match.group()
            unitalicised_semicolon_context_reduced = WHITESPACE_RUN_PATTERN.sub(
                repl=' ',
                string=unitalicised_semicolon_context.strip(),
            )
            raise LintException(
                f'unitalicised semicolon after supplied Jyutping in `{unitalicised_semicolon_context_reduced}` '
                f'(suppress with caret before semicolon if legitimate)'
            )

    @staticmethod
    def lint_annotation_headword(character: str, content: str):
        for match in LINTING_WILLIAMS_LOCATED_ITEM_PATTERN.finditer(string=content):
            headword_run = match.group(LINTING_WILLIAMS_LOCATED_ITEM_HEADWORD_RUN_GROUP)
            item_content = match.group(LINTING_WILLIAMS_LOCATED_ITEM_CONTENT_GROUP)

            headword_characters = {
                character
                for run in CHINESE_RUN_PATTERN.findall(string=CmdIdioms.strip_compositions(headword_run))
                for character in run
                if character not in CLASSICAL_TONE_MARKERS
            }
            potential_characters = ''.join(sorted({character, *headword_characters}))

            if len(potential_characters) == 1:
                if explicit_match := LINTING_ANNOTATION_WITH_HEADWORD_PATTERN.search(string=item_content):
                    if character == explicit_match.group(LINTING_ANNOTATION_WITH_HEADWORD_CHARACTER_GROUP):
                        annotation = explicit_match.group()
                        source = explicit_match.group(LINTING_ANNOTATION_WITH_HEADWORD_SOURCE_GROUP)
                        raise LintException(
                            f'redundant disambiguator {character} in {source} annotation `{annotation}` '
                            f'(suppress with caret before colon if legitimate)'
                        )
            else:
                if ambiguous_match := LINTING_ANNOTATION_WITHOUT_HEADWORD_PATTERN.search(string=item_content):
                    annotation = ambiguous_match.group()
                    source = ambiguous_match.group(LINTING_ANNOTATION_WITHOUT_HEADWORD_SOURCE_GROUP)
                    raise LintException(
                        f'ambiguous headword ({potential_characters}) in {source} annotation `{annotation}`'
                    )

    @staticmethod
    def lint_literary_rendering_senses(content: Optional[str]):
        if content is None:
            return

        for sense_match in LINTING_RENDERING_SENSE_PATTERN.finditer(string=content):
            sense_line = sense_match.group().strip()
            sense_type = sense_match.group(LINTING_RENDERING_SENSE_TYPE_GROUP)

            if sense_line.count(met_marker := '(_met._)') > 1:
                raise LintException(f'multiple occurrences of `{met_marker}` in `{sense_line}`')

            sense_renderings_unsplit = (
                sense_match.group(LINTING_RENDERING_SENSE_RENDERINGS_GROUP)
                .replace(met_marker, '')
            )
            sense_renderings = [
                rendering.strip()
                for rendering in COMMA_THEN_SPACES_PATTERN.split(string=sense_renderings_unsplit)
                if rendering
            ]

            if sense_type not in [
                '_speech-assist_',
                '_classifier_',
                '_suffix_',
                '_interjection_',
                '_onomatopoeia_',
                '_adjective-like_',
                '_adverb-like_',
                '_auxiliary-like_',
                '_conjunction-like_',
                '_determiner-like_',
                '_noun-like_',
                '_preposition-like_',
                '_pronoun-like_',
                '_postposition-like_',
                '_verb-like_',
            ]:
                raise LintException(f'invalid sense type `{sense_type}` in `{sense_line}`')

            if sense_type in ['_classifier_', '_suffix_']:
                if sense_renderings:
                    raise LintException(f'non-empty renderings for sense type `{sense_type}` in `{sense_line}`')
            elif sense_type in ['_speech-assist_']:
                for supplied_rendering in sense_renderings:
                    if not (supplied_rendering.startswith('^[') and supplied_rendering.endswith(']')):
                        raise LintException(
                            f'non-empty rendering for sense type `{sense_type}` in `{sense_line}` '
                            f'(suppress with caret and ensure fully supplied if legitimate)'
                        )
            else:
                if not sense_renderings:
                    raise LintException(f'empty renderings for sense type `{sense_type}` in `{sense_line}`')

            if sense_type == '_verb-like_':
                for verb_rendering in sense_renderings:
                    if not (verb_rendering.startswith('^') or verb_rendering.startswith('[to] ')):
                        raise LintException(
                            f'missing infinitive `[to] ` for `{verb_rendering}` in `{sense_line}` '
                            f'(suppress with caret at start of rendering if legitimate)'
                        )

    @staticmethod
    def lint_character_jyutping_consistency(content: Optional[str]):
        if content is None:
            return

        for item_match in LINTING_JYUTPING_ITEM_PATTERN.finditer(string=content):
            item_content = item_match.group()
            character_content = item_match.group(LINTING_JYUTPING_ITEM_CHARACTER_CONTENT_GROUP)
            jyutping = item_match.group(LINTING_JYUTPING_ITEM_JYUTPING_GROUP)

            characters, is_term = LINTING_LENTICULAR_BRACKETED_TERM_PATTERN.subn(
                repl=LINTING_LENTICULAR_BRACKETED_TERM_REPL,
                string=CmdIdioms.strip_compositions(character_content).replace('、', ''),
            )
            if is_term:
                jyutping_lists = [
                    split_jyutping.split()
                    for split_jyutping in jyutping.split(sep=', ')
                ]
            else:
                jyutping_lists = [jyutping.split()]

            character_count = len(characters)

            for jyutping_list in jyutping_lists:
                jyutping_count = len(jyutping_list)
                if character_count != jyutping_count:
                    raise LintException(
                        f'inconsistent character count `{character_count}` vs Jyutping count `{jyutping_count}` '
                        f'in `{item_content}`'
                    )

    @staticmethod
    def lint_canonicality(is_canonical: bool, w_content: str, p_content: Optional[str], e_content: Optional[str],
                          heading_content: str):
        stripped_w_content = CmdIdioms.strip_comments(w_content).strip()
        redirect_phrase = 'for the canonical'

        is_w_canonical = (
                stripped_w_content != '[[Not present]]' and redirect_phrase not in stripped_w_content
                or LINTING_W_CONTENT_CANONICAL_ITEM_PATTERN.search(string=stripped_w_content)
        )
        is_p_canonical = (
            p_content is not None
            and (definition_first_lines := LINTING_P_CONTENT_ITEM_PATTERN.findall(string=p_content))
            and any(redirect_phrase not in line for line in definition_first_lines)
        )
        is_e_canonical = e_content is not None

        if is_w_canonical or is_p_canonical or is_e_canonical:
            if not is_canonical:
                raise LintException(f'expected `{heading_content}` to be canonical')
        else:
            if is_canonical:
                raise LintException(f'expected `{heading_content}` to be non-canonical')

    @staticmethod
    def lint_additionality(is_canonical: bool, is_added: bool, character_run: str, williams_run: str, character: str,
                           williams_locators: list['WilliamsLocator'], w_content: str, heading_content: str):
        is_williams_present = w_content.strip() != '[[Not present]]'
        redirect_verbs = ['corrected', 'normalised', 'exemplified']
        locator_lines = [williams_locator.content for williams_locator in williams_locators]

        if is_williams_present and character not in '\n'.join(locator_lines):
            raise LintException(
                f'character `{character}` not present in at least one Williams locator under `{heading_content}`'
            )

        if any(
            same_romanisation_locator_line := line
            for line in locator_lines
            if (
                line.count('_') == 2
                and williams_run in line.replace(f'^{williams_run}', '')
            )
        ):
            raise LintException(
                f'same-romanisation Williams locator `{same_romanisation_locator_line}` under `{heading_content}` '
                f'(suppress with caret before opening underscore if legitimate (e.g. for disambiguation))'
            )

        are_locators_all_redirected = all(
            character not in line
            or any(v in line for v in redirect_verbs)
            or (
                line.count('_') == 2
                and all(w not in line for w in williams_run.split())
            )
            for line in locator_lines
        )
        is_heading_edited = any(
            '``' in run
            for run in [character_run, williams_run]
        )
        is_alternative_given = any(
            f'read {williams}' in w_content.lower()
            for williams in williams_run.lower().split()
        )

        if are_locators_all_redirected and not is_heading_edited:
            if not is_canonical and is_williams_present:
                raise LintException(f'expected `{heading_content}` to be `[[Not present]]` in Williams')
            if not (is_added or is_alternative_given):
                raise LintException(f'expected `{heading_content}` to be added ')
        else:
            if is_added:
                raise LintException(f'expected `{heading_content}` to be non-added ')

    @staticmethod
    def lint_fan_wan_same_romanisation(williams_run: str, f_content: str, heading_content: str):
        if williams_run in f_content.replace(f'^{williams_run}', ''):
            raise LintException(
                f'same-romanisation Fan Wan locator under `{heading_content}` '
                f'(suppress with caret before opening underscore if legitimate (e.g. for uncertainty))'
            )

    @staticmethod
    def lint_reading_attestation_consistency(jyutping: str, t_content: Optional[str],
                                             reading_attestations: Optional[list['ReadingVariation']],
                                             heading_content: str):
        if not reading_attestations:
            if t_content is None:
                return

            if not (stripped_content := t_content.strip()):
                return

            if stripped_content == '[[Not applicable]]':
                return

            if stripped_content != (negative_null_attestation := f'[[None; {jyutping} is common]]'):
                raise LintException(
                    f'negative reading attestation under `{heading_content}` '
                    f'does not match `{negative_null_attestation}`'
                )

            return

        if len(reading_attestations) > 1:
            raise LintException(f'reading attestation under `{heading_content}` has multiple items')

        if reading_attestations[0].jyutping != jyutping:
            raise LintException(f'reading attestation under `{heading_content}` does not match canonical reading')

    @staticmethod
    def lint_reading_variation_order(reading_variations: Optional[list['ReadingVariation']]):
        if reading_variations is None:
            return

        jyutping_list = [reading_variation.jyutping for reading_variation in reading_variations]

        if len(set(jyutping_list)) < len(jyutping_list):
            raise LintException(f'duplicates amongst reading variations {jyutping_list}')

        if jyutping_list != sorted(jyutping_list):
            raise LintException(f'reading variations {jyutping_list} not in sorted order')

    @staticmethod
    def lint_literary_rendering_order(literary_renderings: Optional[list['LiteraryRendering']]):
        if literary_renderings is None:
            return

        terms_readable = [
            f'{CmdIdioms.strip_compositions(literary_rendering.term)} {literary_rendering.baxter_list[0]}'
            for literary_rendering in literary_renderings
        ]
        sorted_terms_readable = [
            f'{CmdIdioms.strip_compositions(literary_rendering.term)} {literary_rendering.baxter_list[0]}'
            for literary_rendering in sorted(literary_renderings)
        ]
        if terms_readable != sorted_terms_readable:
            raise LintException(
                f'literary renderings {terms_readable} not in sorted order (expected {sorted_terms_readable})'
            )

    @staticmethod
    def lint_cantonese_entry_order(cantonese_entries: Optional[list['CantoneseEntry']]):
        if cantonese_entries is None:
            return

        terms_readable = [
            f'{CmdIdioms.strip_compositions(cantonese_entry.term)} {cantonese_entry.jyutping_list[0]}'
            for cantonese_entry in cantonese_entries
        ]
        sorted_terms_readable = [
            f'{CmdIdioms.strip_compositions(cantonese_entry.term)} {cantonese_entry.jyutping_list[0]}'
            for cantonese_entry in sorted(cantonese_entries)
        ]
        if terms_readable != sorted_terms_readable:
            raise LintException(
                f'Cantonese entries {terms_readable} not in sorted order (expected {sorted_terms_readable})'
            )

    @staticmethod
    def extract_radical_strokes_list(content: str) -> list['RadicalStrokes']:
        return [
            RadicalStrokes(radical_strokes_run)
            for match in CHARACTER_ENTRY_RADICAL_STROKES_PATTERN.finditer(string=content)
            if (
                radical_strokes_run := match.group(CHARACTER_ENTRY_RADICAL_STROKES_RUN_GROUP),
            )
        ]

    @staticmethod
    def extract_unicode_code_point(content: str) -> str:
        stripped_content = content.strip()

        if not (match := UNICODE_CODE_POINT_PATTERN.fullmatch(string=stripped_content)):
            raise LintException(f'invalid Unicode code point `{stripped_content}`')

        return match.group()

    @staticmethod
    def extract_alternative_forms(content: Optional[str], jyutping: str) -> Optional[list['AlternativeForm']]:
        if content is None:
            return None

        return [
            AlternativeForm(character_or_link, jyutping, qualifier)
            for match in CHARACTER_ENTRY_ALTERNATIVE_FORM_ITEM_PATTERN.finditer(string=content)
            if (
                character_or_link := match.group(CHARACTER_ENTRY_ALTERNATIVE_FORM_CHARACTER_OR_LINK_GROUP),
                qualifier := match.group(CHARACTER_ENTRY_ALTERNATIVE_FORM_QUALIFIER_GROUP),
            )
        ]

    @staticmethod
    def extract_etymological_equivalents(content: Optional[str], jyutping: str) -> Optional[list['AlternativeForm']]:
        if content is None:
            return None

        return [
            AlternativeForm(link, jyutping, qualifier='')
            for match in CHARACTER_ENTRY_ETYMOLOGICAL_EQUIVALENTS_PATTERN.finditer(string=content)
            if (
                link := match.group(CHARACTER_ENTRY_ETYMOLOGICAL_EQUIVALENT_LINK_GROUP)
            )
        ]

    @staticmethod
    def extract_reading_variations(content: Optional[str]) -> Optional[list['ReadingVariation']]:
        if content is None:
            return None

        return [
            ReadingVariation(raw_jyutping)
            for match in CHARACTER_ENTRY_READING_VARIATION_ITEM_PATTERN.finditer(string=content)
            if (
                raw_jyutping := match.group(CHARACTER_ENTRY_READING_VARIATION_RAW_JYUTPING_GROUP),
            )
        ]

    @staticmethod
    def extract_williams_locators(content: str) -> list['WilliamsLocator']:
        return [
            WilliamsLocator(page, position, entry_marker, entry_number, whitespace,
                            headword_run, clarification_run, redirection_run)
            for match in CHARACTER_ENTRY_WILLIAMS_LOCATOR_PATTERN.finditer(string=content)
            if (
                page := match.group(CHARACTER_ENTRY_WILLIAMS_LOCATOR_PAGE_GROUP),
                position := match.group(CHARACTER_ENTRY_WILLIAMS_LOCATOR_POSITION_GROUP),
                entry_marker := match.group(CHARACTER_ENTRY_WILLIAMS_LOCATOR_ENTRY_MARKER_GROUP),
                entry_number := match.group(CHARACTER_ENTRY_WILLIAMS_LOCATOR_ENTRY_NUMBER_GROUP),
                whitespace := match.group(CHARACTER_ENTRY_WILLIAMS_LOCATOR_SPACES_GROUP),
                headword_run := match.group(CHARACTER_ENTRY_WILLIAMS_LOCATOR_HEADWORD_RUN_GROUP),
                clarification_run := match.group(CHARACTER_ENTRY_WILLIAMS_LOCATOR_CLARIFICATION_RUN_GROUP),
                redirection_run := match.group(CHARACTER_ENTRY_WILLIAMS_LOCATOR_REDIRECTION_RUN_GROUP),
            )
        ]

    @staticmethod
    def extract_literary_renderings(content: Optional[str], character: str, page_heading_jyutping: str
                                    ) -> Optional[list['LiteraryRendering']]:
        if content is None:
            return None

        return [
            LiteraryRendering(term, disambiguation_suffix, baxter_content, sense_content,
                              character, page_heading_jyutping)
            for match in CHARACTER_ENTRY_LITERARY_RENDERING_ITEM_PATTERN.finditer(string=content)
            if (
                term := match.group(CHARACTER_ENTRY_LITERARY_RENDERING_TERM_GROUP),
                disambiguation_suffix := match.group(CHARACTER_ENTRY_LITERARY_RENDERING_DISAMBIGUATION_SUFFIX_GROUP),
                baxter_content := match.group(CHARACTER_ENTRY_LITERARY_RENDERING_BAXTER_CONTENT_GROUP),
                sense_content := match.group(CHARACTER_ENTRY_LITERARY_RENDERING_SENSE_CONTENT_GROUP),
            )
        ]

    @staticmethod
    def extract_cantonese_entries(content: Optional[str], page_heading_jyutping: str
                                  ) -> Optional[list['CantoneseEntry']]:
        if content is None:
            return None

        return [
            CantoneseEntry(term, disambiguation_suffix, jyutping_content, page_heading_jyutping)
            for match in CHARACTER_ENTRY_CANTONESE_ENTRY_ITEM_PATTERN.finditer(string=content)
            if (
                term := match.group(CHARACTER_ENTRY_CANTONESE_ENTRY_TERM_GROUP),
                disambiguation_suffix := match.group(CHARACTER_ENTRY_CANTONESE_ENTRY_DISAMBIGUATION_SUFFIX_GROUP),
                jyutping_content := match.group(CHARACTER_ENTRY_CANTONESE_ENTRY_JYUTPING_CONTENT_GROUP),
            )
        ]

    @staticmethod
    def extract_see_also_links(content: Optional[str]) -> Optional[list['SeeAlsoLink']]:
        if content is None:
            return None

        return [
            SeeAlsoLink(content, jyutping, character_content, is_canonical)
            for match in CHARACTER_ENTRY_SEE_ALSO_ITEM_PATTERN.finditer(string=content)
            if (
                content := match.group(CHARACTER_ENTRY_SEE_ALSO_CONTENT_GROUP),
                is_canonical := match.group(CHARACTER_ENTRY_SEE_ALSO_OPENING_BRACKET_GROUP) is None,
                character_content := match.group(CHARACTER_ENTRY_SEE_ALSO_CHARACTER_CONTENT_GROUP),
                jyutping := match.group(CHARACTER_ENTRY_SEE_ALSO_JYUTPING_GROUP),
            )
        ]

    @staticmethod
    def extract_indexing_text(content: str) -> str:
        text = content

        # Normalise and remove diacritics
        text = unicodedata.normalize('NFD', text)
        if non_spacing_marks := {c for c in set(text) if unicodedata.category(c) == 'Mn'}:
            text = ''.join(c for c in text if c not in non_spacing_marks)

        # Normalise common ligatures without Unicode decomposition
        text = text.replace('Æ', 'Ae')
        text = text.replace('æ', 'ae')
        text = text.replace('Œ', 'Oe')
        text = text.replace('œ', 'oe')

        # Remove boilerplate
        text = text.replace('[[Not applicable]]', '')
        text = text.replace('[[Not present]]', '')
        if INDEXING_ELLIPSIS_ITEM_NECESSITY in text:
            text = INDEXING_ELLIPSIS_ITEM_PATTERN.sub(repl='', string=text)
        text = INDEXING_REDIRECTION_PATTERN.sub(repl='', string=text)

        # Convert textual CMD syntax
        text = CmdIdioms.strip_comments(text)
        text = CmdIdioms.strip_compositions(text)
        if INDEXING_LINK_NECESSITY in text:
            text = INDEXING_PAGE_LINK_PATTERN.sub(repl=INDEXING_PAGE_LINK_REPL, string=text)
            text = INDEXING_ENTRY_LINK_PATTERN.sub(repl=INDEXING_ENTRY_LINK_REPL, string=text)
            text = INDEXING_LOCAL_ENTRY_LINK_PATTERN.sub(repl=INDEXING_LOCAL_ENTRY_LINK_REPL, string=text)
        if INDEXING_SPECIFIED_LINK_NECESSITY in text:
            text = INDEXING_SPECIFIED_LINK_PATTERN.sub(repl=INDEXING_SPECIFIED_LINK_REPL, string=text)
        if INDEXING_REFERENCED_LINK_NECESSITY in text:
            text = INDEXING_REFERENCED_LINK_PATTERN.sub(repl=INDEXING_REFERENCED_LINK_REPL, string=text)
        if INDEXING_BAXTER_NOTATION_NECESSITY in text:
            text = INDEXING_BAXTER_NOTATION_PATTERN.sub(repl=INDEXING_BAXTER_NOTATION_REPL, string=text)
        text = text.replace('[[', '(')
        text = text.replace(']]', ')')
        if INDEXING_NON_BREAKING_SPACE_NECESSITY in text:
            text = INDEXING_NON_BREAKING_SPACE_PATTERN.sub(repl=' ', string=text)
        if INDEXING_BROAD_RIMES_NECESSITY in text:
            text = INDEXING_BROAD_RIMES_PATTERN.sub(repl=INDEXING_BROAD_RIMES_REPL, string=text)
        if INDEXING_COLLECTED_RIMES_NECESSITY in text:
            text = INDEXING_COLLECTED_RIMES_PATTERN.sub(repl=INDEXING_COLLECTED_RIMES_REPL, string=text)
        text = text.replace('K. ', '《康熙字典》')

        # Remove non-textual CMD syntax
        text = text.replace('<`', '')
        text = text.replace('`>', '')
        text = INDEXING_BLOCK_FENCE_PATTERN.sub(repl='', string=text)
        text = text.replace('  - ', '')
        text = text.replace('  * ', '')
        text = INDEXING_NUMBERED_ITEM_PATTERN.sub(repl='', string=text)
        text = INDEXING_BACKSLASH_CONTINUATION_PATTERN.sub(repl='', string=text)
        if INDEXING_LANG_ATTRIBUTE_NECESSITY in text:
            text = INDEXING_LANG_ATTRIBUTE_PATTERN.sub(repl='', string=text)
        text = text.replace('^', '')
        text = text.replace('@', '')
        text = text.replace('::', '')
        text = text.replace('(:', '')
        text = text.replace(':)', '')

        # Remove square brackets
        text = text.replace('[', '')
        text = text.replace(']', '')

        # Normalise whitespace
        text = text.strip()
        text = WHITESPACE_RUN_PATTERN.sub(repl=' ', string=text)

        # Convert explicit edits
        if INDEXING_INS_NECESSITY in text:
            text = INDEXING_INS_OPENING_PATTERN.sub(repl=INDEXING_INS_REPL, string=text)
            text = INDEXING_INS_CLOSING_PATTERN.sub(repl=INDEXING_INS_REPL, string=text)
        if INDEXING_DEL_NECESSITY in text:
            text = INDEXING_DEL_OPENING_PATTERN.sub(repl=INDEXING_DEL_REPL, string=text)
            text = INDEXING_DEL_CLOSING_PATTERN.sub(repl=INDEXING_DEL_REPL, string=text)

        # Simplify edits that have become redundant
        if INDEXING_DELETION_EDIT_NECESSITY in text and INDEXING_INSERTION_EDIT_NECESSITY in text:
            text = INDEXING_REDUNDANT_EDIT_PATTERN.sub(repl=INDEXING_REDUNDANT_EDIT_REPL, string=text)

        # Remove insertion markers
        text = text.replace('``', '')

        return text

class RadicalStrokes:
    radical: str
    stroke_count: int

    def __init__(self, radical_strokes_run: str):
        if not (match := RADICAL_STROKES_PATTERN.fullmatch(string=radical_strokes_run)):
            raise LintException(f'invalid radical strokes run `{radical_strokes_run}`')

        radical = match.group(RADICAL_STROKES_RADICAL_GROUP)
        stroke_count = int(match.group(RADICAL_STROKES_STROKE_COUNT_GROUP))

        if radical not in KANGXI_RADICALS:
            if radical in CJK_UNIFIED_IDEOGRAPH_RADICALS:
                translation_table = str.maketrans(CJK_UNIFIED_IDEOGRAPH_RADICALS, KANGXI_RADICALS)
                expected_radical = radical.translate(translation_table)
                suggestion = f' (did you mean {Utilities.unicode_code_point(expected_radical)} `{expected_radical}`?)'
            else:
                suggestion = ''

            raise LintException(f'invalid radical `{radical}`{suggestion}')

        self.radical = radical
        self.stroke_count = stroke_count

    def __eq__(self, other):
        return self.identity() == other.identity()

    def __hash__(self):
        return hash(self.identity())

    def __lt__(self, other):
        return self.identity() < other.identity()

    def __str__(self):
        return f'{self.radical} + {self.stroke_count}'

    def identity(self) -> tuple[str, int]:
        return self.radical, self.stroke_count


class AlternativeForm:
    content: str
    character: str
    jyutping: str
    qualifier: str
    linked_tone: Optional[str]

    def __init__(self, character_or_link: str, jyutping: str, qualifier: str):
        if not (match := ALTERNATIVE_FORM_LINK_PATTERN.fullmatch(
            string=CmdIdioms.strip_compositions(character_or_link),
        )):
            raise LintException(f'invalid alternative form link `{character_or_link}`')

        dollar = match.group(ALTERNATIVE_FORM_LINK_DOLLAR_GROUP)
        character = match.group(ALTERNATIVE_FORM_LINK_CHARACTER_GROUP)
        tone = match.group(ALTERNATIVE_FORM_LINK_TONE_GROUP)
        caret = match.group(ALTERNATIVE_FORM_LINK_CARET_GROUP)

        if dollar and not tone:
            raise LintException(f'missing tone number in alternative form link `{character_or_link}`')

        if tone and not dollar:
            raise LintException(f'missing dollar sign in alternative form link `{character_or_link}`')

        if tone and not caret and jyutping[-1] != tone:
            raise LintException(
                f'wrong tone in alternative form link `{character_or_link}` '
                f'(suppress with caret after tone number if legitimate)'
            )

        self.content = character_or_link
        self.character = character
        self.jyutping = jyutping
        self.qualifier = qualifier
        self.linked_tone = tone


class ReadingVariation:
    is_changed: bool
    jyutping: str
    unchanged_jyutping: Optional[str]
    effective_jyutping: str
    is_redirect_necessary: bool

    def __init__(self, raw_jyutping: str):
        if unchanged_match := READING_VARIATION_UNCHANGED_PATTERN.fullmatch(string=raw_jyutping):
            is_changed = False
            jyutping = unchanged_match.group(READING_VARIATION_UNCHANGED_JYUTPING_GROUP)
            unchanged_jyutping = None
            effective_jyutping = jyutping
            caret = unchanged_match.group(READING_VARIATION_UNCHANGED_CARET_GROUP)

        elif changed_match := READING_VARIATION_CHANGED_PATTERN.fullmatch(string=raw_jyutping):
            is_changed = True
            jyutping = changed_match.group(READING_VARIATION_CHANGED_JYUTPING_GROUP)
            unchanged_jyutping = changed_match.group(READING_VARIATION_CHANGED_UNCHANGED_JYUTPING_GROUP)
            changed_tone = changed_match.group(READING_VARIATION_CHANGED_TONE_GROUP)
            caret = changed_match.group(READING_VARIATION_CHANGED_CARET_GROUP)

            if unchanged_jyutping[-1] == changed_tone:
                raise LintException(f'changed-tone reading variation `{jyutping}` does not change tone')

            effective_jyutping = unchanged_jyutping[:-1] + changed_tone

        else:
            raise LintException(f'invalid reading variation `{raw_jyutping}`')

        is_redirect_necessary = not caret

        self.is_changed = is_changed
        self.jyutping = jyutping
        self.unchanged_jyutping = unchanged_jyutping
        self.effective_jyutping = effective_jyutping
        self.is_redirect_necessary = is_redirect_necessary


class SeeAlsoLink:
    is_canonical: bool
    content: str
    character_content: str
    jyutping: str

    def __init__(self, content: str, jyutping: str, character_content: str, is_canonical: bool):
        self.is_canonical = is_canonical
        self.content = content
        self.character_content = character_content
        self.jyutping = jyutping

    def link_content(self) -> str:
        return f'${self.character_content}{self.jyutping}'


class WilliamsLocator:
    page_grouping: int
    page: str
    page_clean: str
    page_number: int
    position: str
    entry_marker: str
    entry_number: Optional[int]
    headword_run: str
    unedited_headword_run: str
    clarification_run: str
    redirection_run: str
    content: str

    def __init__(self, page: str, position: str, entry_marker: Optional[str], entry_number: Optional[str],
                 whitespace: str, headword_run: str, clarification_run: str, redirection_run: str):
        content = (
            f'- [[Page~{page}{position}{entry_marker}{whitespace}{headword_run}{clarification_run}{redirection_run}]]'
        )

        if whitespace != ' ':
            raise LintException(
                f'whitespace `{whitespace}` is not a single space in Williams locator `{content}`'
            )

        if not WILLIAMS_TONE_PATTERN.search(string=content):
            raise LintException(f'missing Williams tone in Williams locator `{content}`')

        if not entry_marker:
            raise LintException(f'missing entry marker ` #{{number}}:` after `Page~{page}` in `{content}`')

        page_clean = WILLIAMS_PAGE_SLUG_SUFFIX_PATTERN.sub(repl='', string=page)
        page_number = int(DIGITS_PATTERN.search(string=page).group())

        if page_number >= 41:
            page_grouping = 3
        elif '*' in page:
            page_grouping = 2
        else:
            page_grouping = 1

        if entry_number is not None:
            entry_number = int(entry_number)

        if not CHINESE_RUN_PATTERN.search(string=headword_run):
            if any(verb in clarification_run for verb in ['exemplified', 'assumed']):
                unedited_headword_run = ''
            else:
                unedited_headword_run = ROUND_BRACKETED_JYUTPING_PATTERN.sub(repl='', string=headword_run)
        else:
            unedited_headword_run = (
                INSERTION_PATTERN.sub(repl='', string=headword_run)
                .replace('~~', '')
                .replace('::', '')
            )

        self.page_grouping = page_grouping
        self.page = page
        self.page_clean = page_clean
        self.page_number = page_number
        self.position = position
        self.entry_marker = entry_marker
        self.entry_number = entry_number
        self.headword_run = headword_run
        self.unedited_headword_run = unedited_headword_run
        self.clarification_run = clarification_run
        self.redirection_run = redirection_run
        self.content = content

    def __eq__(self, other):
        return self.identity() == other.identity()

    def __hash__(self):
        return hash(self.identity())

    def __lt__(self, other):
        return self.identity() < other.identity()

    def identity(self):
        return self.page_grouping, self.page_number, self.entry_number


class LiteraryRendering:
    term: str
    disambiguation_suffix: str
    baxter_list: list[str]
    page_heading_jyutping: str

    def __init__(self, term: str, disambiguation_suffix: str, baxter_content: str, sense_content: str,
                 character: str, page_heading_jyutping: str):
        baxter_list = baxter_content.split(sep=', ')
        baxter_set = set(baxter_list)

        if len(baxter_set) < len(baxter_list):
            raise LintException(f'duplicate Baxter transcriptions in `{baxter_content}` for literary term `{term}`')

        LiteraryRendering.lint_disambiguation_suffix_consistency(term, disambiguation_suffix, baxter_list)

        self.term = term
        self.disambiguation_suffix = disambiguation_suffix
        self.baxter_list = baxter_list
        self.character = character
        self.page_heading_jyutping = page_heading_jyutping
        self.sense_content = sense_content

    def __lt__(self, other):
        return self.sorting_rank() < other.sorting_rank()

    def sortable_baxter_list(self) -> list[str]:
        return [
            baxter.translate(str.maketrans('XH', '23'))
            for baxter in self.baxter_list
        ]

    def sorting_rank(self) -> tuple[list[str], list[str], str]:
        return (
            sortable_baxter_list := self.sortable_baxter_list(),
            sortable_baxter_list[0].split(),
            CmdIdioms.strip_compositions(self.term),
        )

    def url(self) -> str:
        url_path = self.url_path()
        url_fragment = self.url_fragment()
        return f'/{url_path}#{url_fragment}'

    def url_path(self) -> str:
        return f'entries/{self.page_heading_jyutping}'

    def url_fragment(self) -> str:
        return f'rendering-{CmdIdioms.strip_compositions(self.term)}{self.disambiguation_suffix}'

    def split(self) -> list['LiteraryRendering']:
        return [
            LiteraryRendering(self.term, self.disambiguation_suffix, split_baxter, self.sense_content,
                              self.character, self.page_heading_jyutping)
            for split_baxter in self.baxter_list
        ]

    @staticmethod
    def lint_disambiguation_suffix_consistency(term: str, disambiguation_suffix: str, baxter_list: list[str]):
        if disambiguation_suffix == '-level':
            for baxter in baxter_list:
                if baxter[-1] in 'XHptk':
                    raise LintException(
                        f'Baxter transcription `{baxter}` is not level '
                        f'for literary term `{term}{disambiguation_suffix}`'
                    )
            return

        if disambiguation_suffix == '-rising':
            for baxter in baxter_list:
                if baxter[-1] != 'X':
                    raise LintException(
                        f'Baxter transcription `{baxter}` is not rising '
                        f'for literary term `{term}{disambiguation_suffix}`'
                    )
            return

        if disambiguation_suffix == '-departing':
            for baxter in baxter_list:
                if baxter[-1] != 'H':
                    raise LintException(
                        f'Baxter transcription `{baxter}` is not departing '
                        f'for literary term `{term}{disambiguation_suffix}`'
                    )
            return

        if disambiguation_suffix == '-entering':
            for baxter in baxter_list:
                if baxter[-1] not in 'ptk':
                    raise LintException(
                        f'Baxter transcription `{baxter}` is not entering '
                        f'for literary term `{term}{disambiguation_suffix}`'
                    )
            return

        if disambiguation_suffix == '-unvoiced':
            for baxter in baxter_list:
                if baxter[0] not in "ptk'sx":
                    raise LintException(
                        f'Baxter transcription `{baxter}` is not contrastively unvoiced '
                        f'for literary term `{term}{disambiguation_suffix}`'
                    )
            return

        if disambiguation_suffix == '-voiced':
            for baxter in baxter_list:
                if baxter[0] not in 'bdgzh':
                    raise LintException(
                        f'Baxter transcription `{baxter}` is not contrastively voiced '
                        f'for literary term `{term}{disambiguation_suffix}`'
                    )
            return

        if disambiguation_suffix == '-unaspirated':
            for baxter in baxter_list:
                if baxter[0] not in 'ptk' or 'h' in baxter[1:4]:
                    raise LintException(
                        f'Baxter transcription `{baxter}` is not contrastively unaspirated '
                        f'for literary term `{term}{disambiguation_suffix}`'
                    )
            return

        if disambiguation_suffix == '-aspirated':
            for baxter in baxter_list:
                if baxter[0] not in 'ptk' or 'h' not in baxter[1:4]:
                    raise LintException(
                        f'Baxter transcription `{baxter}` is not contrastively aspirated '
                        f'for literary term `{term}{disambiguation_suffix}`'
                    )
            return


class CantoneseEntry:
    term: str
    disambiguation_suffix: str
    jyutping_list: list[str]
    page_heading_jyutping: str

    def __init__(self, term: str, disambiguation_suffix: str, jyutping_content: str, page_heading_jyutping: str):
        jyutping_list = jyutping_content.split(sep=', ')
        jyutping_set = set(jyutping_list)

        if len(jyutping_set) < len(jyutping_list):
            raise LintException(f'duplicate Jyutping readings in `{jyutping_content}` for Cantonese term `{term}`')

        self.term = term
        self.disambiguation_suffix = disambiguation_suffix
        self.jyutping_list = jyutping_list
        self.page_heading_jyutping = page_heading_jyutping

    def __lt__(self, other):
        return self.sorting_rank() < other.sorting_rank()

    def sorting_rank(self) -> tuple[list[str], list[str], str]:
        return (
            self.jyutping_list,
            self.jyutping_list[0].split(),
            CmdIdioms.strip_compositions(self.term),
        )

    def url(self) -> str:
        url_path = f'entries/{self.page_heading_jyutping}'
        url_fragment = f'cantonese-{CmdIdioms.strip_compositions(self.term)}{self.disambiguation_suffix}'
        return f'/{url_path}#{url_fragment}'

    def split(self) -> list['CantoneseEntry']:
        return [
            CantoneseEntry(self.term, self.disambiguation_suffix, split_jyutping, self.page_heading_jyutping)
            for split_jyutping in self.jyutping_list
        ]


class Linter:
    cmd_sources: list['CmdSource']
    entry_pages: list['EntryPage']
    character_entries: list['CharacterEntry']
    literary_renderings: list['LiteraryRendering']
    cantonese_entries: list['CantoneseEntry']

    def __init__(self):
        with open(__file__, 'rb') as linter_file:
            linter_binary = linter_file.read()

        linter_digest = hashlib.sha256(linter_binary).hexdigest()

        cmd_file_names = [
            os.path.normpath(os.path.join(path, file_name)).replace('\\', '/')
            for path, _, file_names in os.walk(os.curdir)
            for file_name in file_names
            if file_name.endswith('.cmd')
        ]

        cached_cmd_source_from_file_name = Linter.load_cache()

        cmd_sources = []

        for file_name in sorted(cmd_file_names):
            try:
                cached_cmd_source = cached_cmd_source_from_file_name[file_name]
                cached_digest = cached_cmd_source.digest
                cached_linter_digest = cached_cmd_source.linter_digest
            except (AttributeError, KeyError):
                cached_cmd_source = None
                cached_digest = None
                cached_linter_digest = None

            with open(file_name, 'rb') as cmd_file:
                content_binary = cmd_file.read()

            digest = hashlib.sha256(content_binary).hexdigest()

            if digest == cached_digest and linter_digest == cached_linter_digest:
                cmd_sources.append(cached_cmd_source)
            else:
                content = content_binary.decode('utf-8')
                cmd_sources.append(CmdSource(file_name, content, digest, linter_digest))

        entry_pages = [
            entry_page
            for cmd_source in cmd_sources
            if (entry_page := cmd_source.entry_page) is not None
        ]
        character_entries = [
            character_entry
            for entry_page in entry_pages
            for character_entry in entry_page.character_entries
        ]
        williams_locators = [
            williams_locator
            for character_entry in character_entries
            for williams_locator in character_entry.williams_locators
        ]
        literary_renderings = [
            literary_rendering
            for entry_page in entry_pages
            for character_entry in entry_page.character_entries
            if (literary_renderings := character_entry.literary_renderings) is not None
            for literary_rendering in literary_renderings
        ]
        cantonese_entries = [
            cantonese_entry
            for entry_page in entry_pages
            for character_entry in entry_page.character_entries
            if (cantonese_entries := character_entry.cantonese_entries) is not None
            for cantonese_entry in cantonese_entries
        ]

        try:
            Linter.lint_page_entry_see_also_reciprocation(entry_pages)
            Linter.lint_character_entry_invariants(character_entries)
            Linter.lint_character_entry_alternative_form_reciprocation(character_entries)
            Linter.lint_character_entry_etymological_equivalent_linkage(character_entries)
            Linter.lint_character_entry_reading_variation_reciprocation(character_entries)
            Linter.lint_character_entry_alternative_form_redirect_reciprocation(character_entries)
            Linter.lint_character_entry_reading_variation_redirect_reciprocation(character_entries)
            Linter.lint_character_entry_literary_rendering_belonging(character_entries)
            Linter.lint_character_entry_literary_rendering_linkage(character_entries)
            Linter.lint_character_entry_see_also_presence(character_entries)
            Linter.lint_character_entry_see_also_reciprocation(character_entries)
            Linter.lint_williams_locator_consistency(williams_locators)
            Linter.lint_literary_rendering_fragment_duplication(literary_renderings)
            Linter.lint_literary_rendering_disambiguation_consistency(literary_renderings)
            Linter.lint_cantonese_entry_url_duplication(cantonese_entries)
            Linter.lint_cantonese_entry_index_table_duplication(cantonese_entries)
            Linter.lint_cantonese_entry_disambiguation_consistency(cantonese_entries)
        except LintException as lint_exception:
            print(f'Error: {lint_exception.message}', file=sys.stderr)
            sys.exit(1)

        self.cmd_sources = cmd_sources
        self.entry_pages = entry_pages
        self.character_entries = character_entries
        self.williams_locators = williams_locators
        self.literary_renderings = literary_renderings
        self.cantonese_entries = cantonese_entries

    def index_intrapage(self):
        for cmd_source in self.cmd_sources:
            cmd_source.index_self()

    def index_interpage(self):
        self.index_entries()  # entry pages by Jyutping
        self.index_renderings()  # literary renderings by Baxter notation
        self.index_terms()  # Cantonese terms by Jyutping
        self.index_search()  # characters and compositions
        self.index_radicals()  # characters by radical
        self.index_trace()  # trace of Williams entries

    def print_statistics(self):
        page_count = len(self.entry_pages)
        done_count = sum(entry_page.is_done for entry_page in self.entry_pages)
        wip_count = page_count - done_count

        character_count = len(set(character_entry.character for character_entry in self.character_entries))
        character_entry_count = len(self.character_entries)
        entry_character_ratio = character_entry_count / character_count

        entry_page_ratio = character_entry_count / done_count
        projected_character_entry_count = entry_page_ratio * page_count

        added_count = sum(character_entry.is_added for character_entry in self.character_entries)
        present_count = character_entry_count - added_count
        added_fraction = added_count / character_entry_count
        present_fraction = present_count / character_entry_count

        canonical_count = sum(character_entry.is_canonical for character_entry in self.character_entries)
        redirective_count = character_entry_count - canonical_count
        canonical_fraction = canonical_count / character_entry_count
        redirective_fraction = redirective_count / character_entry_count

        todo_count = sum(cmd_source.todo_count for cmd_source in self.cmd_sources)

        print(Utilities.nested_newline_join([
            f'Statistics:',
            f'================================================================',
            f'- {page_count} pages',
            f'  ================================',
            f'  - {done_count}/{page_count} = {done_count / page_count :.1%} done',
            f'  - {wip_count}/{page_count} = {wip_count / page_count :.1%} work in progress',
            f'  ================================',
            f'- {character_entry_count} entries per {done_count} pages done'
            f' = {entry_page_ratio :.2f} entries per page done',
            f'  ================================',
            f'  - {entry_page_ratio :.2f} * {page_count}'
            f' = {projected_character_entry_count :.1f} entries projected',
            f'  ================================',
            f'- {character_entry_count} entries per {character_count} characters'
            f' = {entry_character_ratio :.2f} entries per character',
            f'  ================================',
            f'  - {present_count}/{character_entry_count} = {present_fraction :.1%} of headings present in Williams',
            f'  - {added_count}/{character_entry_count} = {added_fraction :.1%} of headings added by Conway',
            f'  ================================',
            f'  ================================',
            f'  - {canonical_count}/{character_entry_count} = {canonical_fraction :.1%} of entries canonical',
            f'  - {redirective_count}/{character_entry_count} = {redirective_fraction :.1%} of entries redirective',
            f'  ================================',
            f'- {todo_count} TODO',
            f'================================================================',
        ]))

    def index_entries(self):
        entry_pages_from_incipit = Utilities.collate_firsts_by_second(
            (entry_page, entry_page.page_title[0])
            for entry_page in self.entry_pages
        )

        with open('entries/index.cmd', 'r', encoding='utf-8') as read_file:
            new_content = content = read_file.read()

        new_content = Linter._replace_incipit_navigator(new_content, entry_pages_from_incipit)
        new_content = Linter._replace_entry_links(new_content, entry_pages_from_incipit)

        if new_content == content:
            return

        with open('entries/index.cmd', 'w', encoding='utf-8') as write_file:
            write_file.write(new_content)

    def index_renderings(self):
        split_literary_renderings = sorted(
            split_literary_rendering
            for literary_rendering in self.literary_renderings
            for split_literary_rendering in literary_rendering.split()
        )

        with open('renderings/index.cmd', 'r', encoding='utf-8') as read_file:
            new_content = content = read_file.read()

        new_content = Linter._replace_renderings_table(new_content, split_literary_renderings)

        if new_content == content:
            return

        with open('renderings/index.cmd', 'w', encoding='utf-8') as write_file:
            write_file.write(new_content)

    def index_terms(self):
        split_cantonese_entries = sorted(
            split_cantonese_entry
            for cantonese_entry in self.cantonese_entries
            for split_cantonese_entry in cantonese_entry.split()
        )

        with open('terms/index.cmd', 'r', encoding='utf-8') as read_file:
            new_content = content = read_file.read()

        new_content = Linter._replace_terms_table(new_content, split_cantonese_entries)

        if new_content == content:
            return

        with open('terms/index.cmd', 'w', encoding='utf-8') as write_file:
            write_file.write(new_content)

    def index_search(self):
        details_from_jyutping_from_character = Utilities.collate_first_by_second_by_third(
            (
                {
                    'isCanonical': character_entry.is_canonical,
                    'williams': character_entry.indexing_williams(),
                    'text': character_entry.indexing_text(),
                },
                character_entry.jyutping,
                character_entry.character,
            )
            for character_entry in self.character_entries
        )
        character_index_json = Utilities.nice_json_string(details_from_jyutping_from_character)

        compositions_from_character = Utilities.collate_firsts_by_second(
            (composition, character_entry.character)
            for character_entry in self.character_entries
            if (composition := character_entry.composition) is not None
        )
        composition_from_character = {
            character: compositions[0]
            for character, compositions in sorted(compositions_from_character.items())
        }
        composition_index_json = Utilities.nice_json_string(composition_from_character)

        with open('search/character-index.json', 'w', encoding='utf-8') as character_index_json_file:
            character_index_json_file.write(character_index_json)

        with open('search/composition-index.json', 'w', encoding='utf-8') as composition_index_json_file:
            composition_index_json_file.write(composition_index_json)

    def index_radicals(self):
        character_entries_from_radical_strokes = Utilities.collate_firsts_by_second(
            (character_entry, radical_strokes)
            for character_entry in self.character_entries
            for radical_strokes in character_entry.radical_strokes_list
        )

        for cmd_source in self.cmd_sources:
            cmd_source.index_radicals(character_entries_from_radical_strokes)

    def index_trace(self):
        character_entries_from_williams_locator = Utilities.collate_firsts_by_second(
            (character_entry, williams_locator)
            for character_entry in self.character_entries
            for williams_locator in character_entry.williams_locators
            if not williams_locator.position
        )

        with open('trace/index.cmd', 'r', encoding='utf-8') as read_file:
            new_content = content = read_file.read()

        new_content = Linter._replace_williams_table(new_content, character_entries_from_williams_locator)

        if new_content == content:
            return

        with open('trace/index.cmd', 'w', encoding='utf-8') as write_file:
            write_file.write(new_content)

    def save_cache(self):
        cached_cmd_source_from_file_name = {
            cmd_source.file_name: cmd_source
            for cmd_source in self.cmd_sources
        }

        with open('.lintcache', 'wb') as cache_file:
            pickle.dump(cached_cmd_source_from_file_name, cache_file)

    @staticmethod
    def load_cache() -> dict[str, 'CmdSource']:
        try:
            with open('.lintcache', 'rb') as cache_file:
                cached_cmd_source_from_file_name = pickle.load(cache_file)
        except (OSError, EOFError, pickle.UnpicklingError):
            return {}

        if not isinstance(cached_cmd_source_from_file_name, dict):
            return {}

        for file_name, cmd_source in cached_cmd_source_from_file_name.items():
            if not isinstance(file_name, str) or not isinstance(cmd_source, CmdSource):
                return {}

        return cached_cmd_source_from_file_name

    @staticmethod
    def _replace_incipit_navigator(content: str, entry_pages_from_incipit: dict[str, list['EntryPage']]) -> str:
        incipit_navigator_content_expected = Utilities.nested_newline_join([
            '<## incipits ##>',
            '<nav class="sideways">',
            '=={.modern}',
            [
                f'- [{incipit_upper}](#{incipit})'
                for incipit in entry_pages_from_incipit
                if (
                    incipit_upper := incipit.upper(),
                )
             ],
            '==',
            '</nav>',
            '<## /incipits ##>',
        ])

        return INCIPIT_NAVIGATOR_PATTERN.sub(
            repl=Utilities.literal_replacement_pattern(incipit_navigator_content_expected),
            string=content,
        )

    @staticmethod
    def lint_page_entry_see_also_reciprocation(entry_pages: list['EntryPage']):
        entry_page_from_jyutping = {
            entry_page.page_title: entry_page
            for entry_page in entry_pages
        }

        for entry_page in entry_pages:
            jyutping = entry_page.page_title

            if (see_also_links := entry_page.page_entry.see_also_links) is None:
                continue

            for see_also_link in see_also_links:
                if (other_jyutping := see_also_link.jyutping) == jyutping:
                    raise LintException(f'self-referential see also link `${jyutping}`')

                if (other_entry_page := entry_page_from_jyutping.get(other_jyutping)) is None:
                    continue

                if not other_entry_page.is_done:
                    continue

                other_see_also_links = other_entry_page.page_entry.see_also_links
                if (
                    other_see_also_links is None
                    or f'${jyutping}' not in [other_link.link_content() for other_link in other_see_also_links]
                ):
                    raise LintException(f'missing see also link `${jyutping}` under page entry for `{other_jyutping}`')

    @staticmethod
    def lint_character_entry_invariants(character_entries: list['CharacterEntry']):
        collated_character_entries_from_character = Utilities.collate_firsts_by_second(
            (character_entry, character_entry.character)
            for character_entry in character_entries
        )

        for character, collated_character_entries in collated_character_entries_from_character.items():
            Linter.lint_character_entry_composition_consistency(character, collated_character_entries)
            Linter.lint_character_entry_radical_strokes_consistency(character, collated_character_entries)
            Linter.lint_character_entry_han_unification_vigilance_consistency(character, collated_character_entries)

    @staticmethod
    def lint_character_entry_composition_consistency(character: str, character_entries: list['CharacterEntry']):
        collated_character_entries_from_composition = Utilities.collate_firsts_by_second(
            (character_entry, character_entry.composition)
            for character_entry in character_entries
        )

        if len(collated_character_entries_from_composition) > 1:
            collation_readable = {
                composition: [str(character_entry) for character_entry in collated_character_entries]
                for composition, collated_character_entries in collated_character_entries_from_composition.items()
            }
            raise LintException(
                f'inconsistent composition under entries for character `{character}`: {collation_readable}'
            )

    @staticmethod
    def lint_character_entry_radical_strokes_consistency(character: str, character_entries: list['CharacterEntry']):
        collated_character_entries_from_radical_strokes_values = Utilities.collate_firsts_by_second(
            (character_entry, tuple(character_entry.radical_strokes_list))
            for character_entry in character_entries
        )

        if len(collated_character_entries_from_radical_strokes_values) > 1:
            collation_readable = {
                tuple(str(radical_strokes) for radical_strokes in radical_strokes_values):
                    [str(character_entry) for character_entry in collated_character_entries]
                for radical_strokes_values, collated_character_entries
                in collated_character_entries_from_radical_strokes_values.items()
            }
            raise LintException(
                f'inconsistent R content under entries for character `{character}`: {collation_readable}'
            )

    @staticmethod
    def lint_character_entry_han_unification_vigilance_consistency(character: str,
                                                                   character_entries: list['CharacterEntry']):
        collated_character_entries_from_h_content = Utilities.collate_firsts_by_second(
            (character_entry, character_entry.h_content)
            for character_entry in character_entries
        )

        if len(collated_character_entries_from_h_content) > 1:
            collation_readable = {
                h_content: [str(character_entry) for character_entry in collated_character_entries]
                for h_content, collated_character_entries in collated_character_entries_from_h_content.items()
            }
            raise LintException(
                f'inconsistent H content under entries for character `{character}`: {collation_readable}'
            )

    @staticmethod
    def lint_character_entry_alternative_form_reciprocation(character_entries: list['CharacterEntry']):
        character_entry_from_jyutping_from_character = Utilities.collate_first_by_second_by_third(
            (character_entry, character_entry.jyutping, character_entry.character)
            for character_entry in character_entries
        )

        for character_entry in character_entries:
            character = character_entry.character
            jyutping = character_entry.jyutping
            universal_link = character_entry.universal_link()

            if (alternative_forms := character_entry.alternative_forms) is None:
                continue

            for alternative_form in alternative_forms:
                other_character = alternative_form.character

                if other_character == character:
                    raise LintException(
                        f'self-referential alternative form `{alternative_form.content}` under `{character_entry}`'
                    )

                if linked_tone := alternative_form.linked_tone:
                    if '(Mainland simplified' in alternative_form.qualifier:
                        raise LintException(
                            f'linked alternative form `{alternative_form.content}` is Mainland simplification '
                            f'under `{character_entry}`'
                        )

                    other_jyutping = jyutping[:-1] + linked_tone

                    try:
                        other_character_entry = (
                            character_entry_from_jyutping_from_character[other_character][other_jyutping]
                        )
                    except KeyError:
                        raise LintException(
                            f'non-existent target for alternative form link `{alternative_form.content}` '
                            f'under `{character_entry}`'
                        )

                    if not any(
                        universal_link in potential_target
                        for redirect_match in LINTING_ALTERNATIVE_FORM_REDIRECT_PATTERN.finditer(
                            string=other_character_entry.entry_content(),
                        )
                        if (
                            potential_target := redirect_match.group(LINTING_ALTERNATIVE_FORM_POTENTIAL_TARGET_GROUP),
                        )
                    ):
                        raise LintException(
                            f'missing alternative form redirect to `{universal_link}` under `{other_character_entry}`'
                        )
                else:
                    try:
                        other_character_entry = (
                            character_entry_from_jyutping_from_character[other_character][jyutping]
                        )
                    except KeyError:
                        other_character_entry = None

                    if other_character_entry and '(Mainland simplified' not in alternative_form.qualifier:
                        raise LintException(
                            f'alternative form `{alternative_form.content}` not linked under `{character_entry}` '
                            f'(suppress with `(Mainland simplified)` if appropriate)'
                        )

    @staticmethod
    def lint_character_entry_etymological_equivalent_linkage(character_entries: list['CharacterEntry']):
        character_entry_from_jyutping_from_character = Utilities.collate_first_by_second_by_third(
            (character_entry, character_entry.jyutping, character_entry.character)
            for character_entry in character_entries
        )

        for character_entry in character_entries:
            character = character_entry.character
            jyutping = character_entry.jyutping

            if (etymological_equivalents := character_entry.etymological_equivalents) is None:
                continue

            for alternative_form in etymological_equivalents:
                other_character = alternative_form.character

                if other_character == character:
                    raise LintException(
                        f'self-referential etymological equivalent `{alternative_form.content}` '
                        f'under `{character_entry}`'
                    )

                other_jyutping = jyutping[:-1] + alternative_form.linked_tone

                try:
                    character_entry_from_jyutping_from_character[other_character][other_jyutping]
                except KeyError:
                    raise LintException(
                        f'non-existent target for alternative form link `{alternative_form.content}` '
                        f'under `{character_entry}`'
                    )

    @staticmethod
    def lint_character_entry_reading_variation_reciprocation(character_entries: list['CharacterEntry']):
        character_entry_from_jyutping_from_character = Utilities.collate_first_by_second_by_third(
            (character_entry, character_entry.jyutping, character_entry.character)
            for character_entry in character_entries
        )

        for character_entry in character_entries:
            character = character_entry.character
            jyutping = character_entry.jyutping
            universal_link = character_entry.universal_link()

            if (reading_variations := character_entry.reading_variations) is None:
                continue

            unchanged_jyutping_candidates = [
                jyutping,
                *[
                    rv.jyutping
                    for rv in reading_variations
                    if not rv.is_changed
                ],
            ]

            for reading_variation in reading_variations:
                other_jyutping = reading_variation.jyutping
                other_unchanged_jyutping = reading_variation.unchanged_jyutping
                other_effective_jyutping = reading_variation.effective_jyutping

                if other_unchanged_jyutping and other_unchanged_jyutping not in unchanged_jyutping_candidates:
                    raise LintException(
                        f'changed-tone reading variation `{other_jyutping}` '
                        f'is not based on one of {unchanged_jyutping_candidates} '
                        f'under {character_entry}'
                    )

                if jyutping in [other_jyutping, other_effective_jyutping]:
                    raise LintException(
                        f'self-referential reading variation `{other_jyutping}` under {character_entry}'
                    )

                try:
                    other_character_entry = (
                        character_entry_from_jyutping_from_character[character][other_effective_jyutping]
                    )
                except KeyError:
                    continue

                if reading_variation.is_redirect_necessary and not any(
                    universal_link in potential_target
                    for redirect_match in LINTING_READING_VARIATION_REDIRECT_PATTERN.finditer(
                        string=other_character_entry.entry_content(),
                    )
                    if (
                        potential_target := redirect_match.group(LINTING_READING_VARIATION_POTENTIAL_TARGET_GROUP),
                    )
                ):
                    raise LintException(
                        f'missing reading variation redirect to `{universal_link}` under `{other_character_entry}` '
                        f'(suppress with caret after reading variation `{other_jyutping}` under `{character_entry}` '
                        f'if reading variation is historically specific etc.)'
                    )

    @staticmethod
    def lint_character_entry_alternative_form_redirect_reciprocation(character_entries: list['CharacterEntry']):
        character_entry_from_jyutping_from_character = Utilities.collate_first_by_second_by_third(
            (character_entry, character_entry.jyutping, character_entry.character)
            for character_entry in character_entries
        )

        for character_entry in character_entries:
            character = character_entry.character

            for redirect_match in LINTING_ALTERNATIVE_FORM_REDIRECT_PATTERN.finditer(
                string=character_entry.entry_content()
            ):
                potential_target = redirect_match.group(LINTING_ALTERNATIVE_FORM_POTENTIAL_TARGET_GROUP)

                if 'TODO' in potential_target:
                    continue

                for link_match in LINTING_LINK_PATTERN.finditer(string=potential_target):
                    link = link_match.group()
                    link_character_content = link_match.group(LINTING_LINK_CHARACTER_CONTENT_GROUP)
                    link_jyutping = link_match.group(LINTING_LINK_JYUTPING_GROUP)

                    link_character = CmdIdioms.strip_compositions(link_character_content)

                    try:
                        linked_character_entry = (
                            character_entry_from_jyutping_from_character[link_character][link_jyutping]
                        )
                    except KeyError:
                        raise LintException(
                            f'link `{link}` points to non-existent entry under `{character_entry}` '
                            f'(suppress with `TODO` if yet to be added)'
                        )

                    if character not in [
                        alternative_form.character
                        for alternative_form in (linked_character_entry.alternative_forms or [])
                    ]:
                        raise LintException(f'missing alternative form `{character}` under `{linked_character_entry}`')

    @staticmethod
    def lint_character_entry_reading_variation_redirect_reciprocation(character_entries: list['CharacterEntry']):
        character_entry_from_jyutping_from_character = Utilities.collate_first_by_second_by_third(
            (character_entry, character_entry.jyutping, character_entry.character)
            for character_entry in character_entries
        )

        for character_entry in character_entries:
            jyutping = character_entry.jyutping

            for redirect_match in LINTING_READING_VARIATION_REDIRECT_PATTERN.finditer(
                string=character_entry.entry_content()
            ):
                potential_target = redirect_match.group(LINTING_READING_VARIATION_POTENTIAL_TARGET_GROUP)

                if 'TODO' in potential_target:
                    continue

                for link_match in LINTING_LINK_PATTERN.finditer(string=potential_target):
                    link = link_match.group()
                    link_character_content = link_match.group(LINTING_LINK_CHARACTER_CONTENT_GROUP)
                    link_jyutping = link_match.group(LINTING_LINK_JYUTPING_GROUP)

                    link_character = CmdIdioms.strip_compositions(link_character_content)

                    try:
                        linked_character_entry = (
                            character_entry_from_jyutping_from_character[link_character][link_jyutping]
                        )
                    except KeyError:
                        raise LintException(
                            f'link `{link}` points to non-existent entry under `{character_entry}` '
                            f'(suppress with `TODO` if yet to be added)'
                        )

                    if jyutping not in [
                        reading_variation.effective_jyutping
                        for reading_variation in (linked_character_entry.reading_variations or [])
                    ]:
                        raise LintException(
                            f'missing (effective) reading variation `{jyutping}` under `{linked_character_entry}`'
                        )

    @staticmethod
    def lint_character_entry_literary_rendering_belonging(character_entries: list['CharacterEntry']):
        for character_entry in character_entries:
            character = character_entry.character

            if (literary_renderings := character_entry.literary_renderings) is None:
                continue

            for literary_rendering in literary_renderings:
                if (alternative_forms := character_entry.alternative_forms) is not None:
                    alternative_characters = [af.character for af in alternative_forms]
                else:
                    alternative_characters = []

                if all(
                    character not in (term := literary_rendering.term)
                    for character in [character, *alternative_characters]
                ):
                    raise LintException(f'literary rendering for `{term}` does not belong under `{character_entry}`')

    @staticmethod
    def lint_character_entry_literary_rendering_linkage(character_entries: list['CharacterEntry']):
        character_entries_from_character = Utilities.collate_firsts_by_second(
            (character_entry, character_entry.character)
            for character_entry in character_entries
        )

        for character_entry in character_entries:
            if (literary_renderings := character_entry.literary_renderings) is None:
                continue

            for literary_rendering in literary_renderings:
                if len(term := literary_rendering.term) == 1:
                    continue

                url = literary_rendering.url()
                link_content = f'[{term}]({url})'

                for term_character in term:
                    try:
                        term_character_entries = character_entries_from_character[term_character]
                    except KeyError:
                        continue

                    other_literary_renderings = [
                        other_lr
                        for term_ce in term_character_entries
                        if (other_lrs := term_ce.literary_renderings) is not None
                        for other_lr in other_lrs
                        if other_lr.term == term_character
                    ]

                    other_linking_lines = [
                        line
                        for other_lr in other_literary_renderings
                        for line in other_lr.sense_content.splitlines()
                        if '- Used in' in line
                        if link_content in line
                    ]

                    if not other_linking_lines:
                        raise LintException(
                            f'missing `- Used in [...]` link `{link_content}` under one of '
                            f'{[other_ce.heading_content for other_ce in term_character_entries]}'
                        )

    @staticmethod
    def lint_character_entry_see_also_presence(character_entries: list['CharacterEntry']):
        collated_character_entries_from_character = Utilities.collate_firsts_by_second(
            (character_entry, character_entry.character)
            for character_entry in character_entries
        )

        for character, collated_character_entries in collated_character_entries_from_character.items():
            if len(collated_character_entries) > 1:
                first_character_entry = collated_character_entries[0]
                other_character_entries = collated_character_entries[1:]

                if not first_character_entry.see_also_links:
                    raise LintException(
                        f'missing see also links for ['
                        f'''{
                            ', '.join(
                                f'`{character_entry.universal_link()}`'
                                for character_entry in other_character_entries
                            )
                        }] '''
                        f'under `{first_character_entry}`'
                    )

    @staticmethod
    def lint_character_entry_see_also_reciprocation(character_entries: list['CharacterEntry']):
        character_entry_from_jyutping_from_character = Utilities.collate_first_by_second_by_third(
            (character_entry, character_entry.jyutping, character_entry.character)
            for character_entry in character_entries
        )

        for character_entry in character_entries:
            character = character_entry.character
            jyutping = character_entry.jyutping
            universal_link = character_entry.universal_link()

            if (see_also_links := character_entry.see_also_links) is None:
                continue

            for see_also_link in see_also_links:
                if (other_jyutping := see_also_link.jyutping) == jyutping:
                    raise LintException(f'self-referential see also link `{universal_link}` under `{character_entry}`')

                if character != (other_character := CmdIdioms.strip_compositions(see_also_link.character_content)):
                    raise LintException(
                        f'wrong character `{other_character}` in see also link `{see_also_link.content}` '
                        f'under `{character_entry}`'
                    )

                try:
                    other_character_entry = character_entry_from_jyutping_from_character[character][other_jyutping]
                except KeyError:
                    if 'TODO' in see_also_link.content:
                        continue
                    else:
                        raise LintException(
                            f'see also link `{see_also_link.content}` under `{character_entry}` '
                            f'points to non-existent entry '
                            f'(suppress with `TODO` if yet to be added)'
                        )

                if see_also_link.is_canonical != other_character_entry.is_canonical:
                    if other_character_entry.is_canonical:
                        raise LintException(
                            f'bracketed see also link `{see_also_link.content}` targeting canonical entry '
                            f'under `{character_entry}`'
                        )
                    else:
                        raise LintException(
                            f'unbracketed see also link `{see_also_link.content}` targeting non-canonical entry '
                            f'under `{character_entry}`'
                        )

                other_see_also_links = other_character_entry.see_also_links
                if (
                    other_see_also_links is None
                    or universal_link not in [other_link.link_content() for other_link in other_see_also_links]
                ):
                    raise LintException(f'missing see also link `{universal_link}` under `{other_character_entry}`')

    @staticmethod
    def lint_williams_locator_consistency(williams_locators: list['WilliamsLocator']):
        collated_williams_locators_from_identity = Utilities.collate_firsts_by_second(
            (williams_locator, williams_locator.identity())
            for williams_locator in williams_locators
        )

        for identity, collated_williams_locators in collated_williams_locators_from_identity.items():
            collated_unedited_headword_runs = set(
                williams_locator.unedited_headword_run.replace('(7)', '(8)')
                for williams_locator in collated_williams_locators
            )
            if len(collated_unedited_headword_runs) > 1:
                williams_locator_lines = [
                    williams_locator.content
                    for williams_locator in collated_williams_locators
                ]
                raise LintException(
                    f'inconsistent unedited headword runs {collated_unedited_headword_runs} '
                    f'in Williams locators {williams_locator_lines}'
                )

    @staticmethod
    def lint_literary_rendering_fragment_duplication(literary_renderings: list['LiteraryRendering']):
        collated_literary_renderings_from_fragment = Utilities.collate_firsts_by_second(
            (literary_rendering, literary_rendering.url_fragment())
            for literary_rendering in literary_renderings
        )

        for fragment, collated_literary_renderings in collated_literary_renderings_from_fragment.items():
            if len(collated_literary_renderings) > 1:
                raise LintException(f'duplicated literary rendering URL fragment `{fragment}`')

    @staticmethod
    def lint_literary_rendering_disambiguation_consistency(literary_renderings: list['LiteraryRendering']):
        collated_literary_renderings_from_term = Utilities.collate_firsts_by_second(
            (literary_rendering, literary_rendering.term)
            for literary_rendering in literary_renderings
        )

        for term, collated_literary_renderings in collated_literary_renderings_from_term.items():
            disambiguation_suffixes = set(
                literary_rendering.disambiguation_suffix
                for literary_rendering in collated_literary_renderings
            )

            if len(collated_literary_renderings) == 1:
                if {''} != disambiguation_suffixes:
                    print(f'Warning: redundant disambiguation suffix for literary rendering for `{term}`')
            else:
                if len(disambiguation_suffixes) > 1 and '' in disambiguation_suffixes:
                    raise LintException(f'missing disambiguation suffix for some literary renderings for `{term}`')

    @staticmethod
    def lint_cantonese_entry_url_duplication(cantonese_entries: list['CantoneseEntry']):
        collated_cantonese_entries_from_url = Utilities.collate_firsts_by_second(
            (cantonese_entry, cantonese_entry.url())
            for cantonese_entry in cantonese_entries
        )

        for url, collated_cantonese_entries in collated_cantonese_entries_from_url.items():
            if len(collated_cantonese_entries) > 1:
                raise LintException(f'duplicated Cantonese entry URL `{url}`')

    @staticmethod
    def lint_cantonese_entry_index_table_duplication(cantonese_entries: list['CantoneseEntry']):
        collated_cantonese_entries_from_index_tuple = Utilities.collate_firsts_by_second(
            (cantonese_entry, (jyutping, cantonese_entry.term, cantonese_entry.disambiguation_suffix))
            for cantonese_entry in cantonese_entries
            for jyutping in cantonese_entry.jyutping_list
        )

        for index_tuple, collated_cantonese_entries in collated_cantonese_entries_from_index_tuple.items():
            if len(collated_cantonese_entries) > 1:
                raise LintException(f'duplicated Cantonese entry index tuple `{index_tuple}`')

    @staticmethod
    def lint_cantonese_entry_disambiguation_consistency(cantonese_entries: list['CantoneseEntry']):
        collated_cantonese_entries_from_term = Utilities.collate_firsts_by_second(
            (cantonese_entry, cantonese_entry.term)
            for cantonese_entry in cantonese_entries
        )

        for term, collated_cantonese_entries in collated_cantonese_entries_from_term.items():
            if len(collated_cantonese_entries) < 2:
                continue

            disambiguation_suffixes = set(
                cantonese_entry.disambiguation_suffix
                for cantonese_entry in collated_cantonese_entries
            )

            if len(disambiguation_suffixes) > 1 and '' in disambiguation_suffixes:
                raise LintException(f'missing disambiguation suffix for some Cantonese entries for `{term}`')

    @staticmethod
    def _replace_entry_links(content: str, entry_pages_from_incipit: dict[str, list['EntryPage']]) -> str:
        entry_links_content_expected = Utilities.nested_newline_join([
            '<## entries ##>',
            [
                [
                    '',
                    f'##{{#{incipit} .modern}} {incipit_upper}',
                    '',
                    '<nav>',
                    '=={.modern}',
                    [
                        f'- {link}{parenthetical_suffix}'
                        for entry_page in entry_pages
                        if (
                            link := f'${entry_page.page_title}',
                            parenthetical_suffix := '' if entry_page.is_done else ' (work in progress)',
                        )
                    ],
                    '==',
                    '</nav>',
                    '',
                ]
                for incipit, entry_pages in entry_pages_from_incipit.items()
                if (
                    incipit_upper := incipit.upper(),
                )
            ],
            '<## /entries ##>',
        ])

        return ENTRY_INDEX_PATTERN.sub(
            repl=Utilities.literal_replacement_pattern(entry_links_content_expected),
            string=content,
        )

    @staticmethod
    def _replace_renderings_table(content: str, split_literary_renderings: list['LiteraryRendering']) -> str:
        renderings_table_content_expected = Utilities.nested_newline_join([
            "<## renderings-table ##>",
            "||||{.wide}",
            "''{.modern}",
            "|^",
            "  //",
            "    ; Baxter notation",
            "    ; Term",
            "    ; Renderings",
            "|:",
            [
                [
                    f'  //',
                    f'    , `{baxter}`',
                    f'    , [{link_text}{parenthetical_suffix}]({url})',
                    f'    ,\n{sense_content}',
                ]
                for split_literary_rendering in split_literary_renderings
                if (
                    baxter := split_literary_rendering.baxter_list[0],
                    link_text := split_literary_rendering.term,
                    parenthetical_suffix := PARENTHETICAL_SUFFIX_PATTERN.sub(
                        repl=PARENTHETICAL_SUFFIX_REPL,
                        string=split_literary_rendering.disambiguation_suffix,
                    ),
                    url := split_literary_rendering.url(),
                    sense_content := indent(
                        text=split_literary_rendering.sense_content.rstrip(),
                        prefix='  ',
                    ),
                )
            ],
            "''",
            "||||",
            "<## /renderings-table ##>",
        ])

        return RENDERINGS_TABLE_PATTERN.sub(
            repl=Utilities.literal_replacement_pattern(renderings_table_content_expected),
            string=content,
        )

    @staticmethod
    def _replace_terms_table(content: str, split_cantonese_entries: list['CantoneseEntry']) -> str:
        terms_table_content_expected = Utilities.nested_newline_join([
            "<## terms-table ##>",
            "||||{.wide}",
            "''{.modern}",
            "|^",
            "  //",
            "    ; Jyutping",
            "    ; Term",
            "|:",
            [
                [
                    f'  //',
                    f'    , {jyutping}',
                    f'    , [{link_text}{parenthetical_suffix}]({url})',
                ]
                for split_cantonese_entry in split_cantonese_entries
                if (
                    jyutping := split_cantonese_entry.jyutping_list[0],
                    link_text := split_cantonese_entry.term,
                    parenthetical_suffix := PARENTHETICAL_SUFFIX_PATTERN.sub(
                        repl=PARENTHETICAL_SUFFIX_REPL,
                        string=split_cantonese_entry.disambiguation_suffix,
                    ),
                    url := split_cantonese_entry.url(),
                )
            ],
            "''",
            "||||",
            "<## /terms-table ##>",
        ])

        return TERMS_TABLE_PATTERN.sub(
            repl=Utilities.literal_replacement_pattern(terms_table_content_expected),
            string=content,
        )

    @staticmethod
    def _replace_williams_table(content: str,
                                character_entries_from_williams_locator: dict['WilliamsLocator',
                                                                              list['CharacterEntry']]) -> str:
        williams_locator_from_number_from_page = Utilities.collate_first_by_second_by_third(
            (williams_locator, williams_locator.entry_number, williams_locator.page)
            for williams_locator in sorted(character_entries_from_williams_locator)
        )

        williams_table_content_expected = Utilities.nested_newline_join([
            "<## williams-table ##>",
            "||||{.wide}",
            "''{.modern}",
            "|^",
            "  //",
            "    ; Page",
            "    ; Entry",
            "    ; Headword run",
            "    ; Modern entry links",
            "|:",
            [
                [
                    [
                        f'  //',
                        *(
                            [f'    ,{{r={entry_count}}} Page~{page}'] if index == 0
                            else []
                        ),
                        f'    ,{{#page-{williams_locator.page_clean}-entry-{number}}} #{number}',
                        f'    ,{{.williams}}{headword_run_cell_space}{unedited_headword_run}',
                        f'    ,',
                        f'      <nav class="sideways">',
                        f'      ==',
                        [
                            f'      - {link_sequence_content}'
                            for character_entries in character_entries_from_character.values()
                            if (
                                link_sequence_content := ', '.join(
                                    (
                                        character_entry.universal_link() if character_entry.is_canonical
                                        else f'({character_entry.universal_link()})'
                                    )
                                    for character_entry in character_entries
                                ),
                            )
                        ],
                        f'      ==',
                        f'      </nav>',
                    ]
                    for index, (number, williams_locator) in enumerate(sorted(williams_locator_from_number.items()))
                    if (
                        character_entries_from_character := Utilities.collate_firsts_by_second(
                            (character_entry, character_entry.character)
                            for character_entry in character_entries_from_williams_locator[williams_locator]
                        ),
                        unedited_headword_run := williams_locator.unedited_headword_run,
                        headword_run_cell_space := ' ' if unedited_headword_run else '',
                    )
                ]
                for page, williams_locator_from_number in williams_locator_from_number_from_page.items()
                if (
                    entry_count := len(williams_locator_from_number),
                )
            ],
            "''",
            "||||",
            "<## /williams-table ##>",
        ])

        return WILLIAMS_TABLE_PATTERN.sub(
            repl=Utilities.literal_replacement_pattern(williams_table_content_expected),
            string=content,
        )


def main():
    linter = Linter()
    linter.index_intrapage()
    linter.index_interpage()
    linter.print_statistics()
    linter.save_cache()


if __name__ == '__main__':
    main()
