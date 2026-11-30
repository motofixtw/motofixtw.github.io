import json,re,sys,urllib.request,xml.etree.ElementTree as ET
URL='https://vipmbr.cpc.com.tw/CPCSTN/ListPriceWebService.asmx/getCPCMainProdListPrice_XML'
raw=urllib.request.urlopen(urllib.request.Request(URL,headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read()
root=ET.fromstring(raw)
want={'92無鉛汽油':'p92','95無鉛汽油':'p95','98無鉛汽油':'p98','超級/高級柴油':'pD'}
out={};date=None
for t in root.iter('Table'):
    d={c.tag:(c.text or '').strip() for c in t}
    if d.get('型別名稱')!='汽柴油零售' or d.get('交貨地點')!='中油自營站':continue
    name=d.get('產品名稱','');key=want.get(name) or ('pD' if '柴油' in name else None)
    if not key or key in out:continue
    out[key]=round(float(d['參考牌價_金額']),1)
    m=re.fullmatch(r'(\d{3})(\d\d)(\d\d)',d.get('牌價生效日期',''))
    if m:date='%04d-%s-%s'%(int(m[1])+1911,m[2],m[3])
if set(out)!={'p92','p95','p98','pD'} or not date:print('parse failed',out,date);sys.exit(1)
out['date']=date;out['src']='台灣中油公告參考零售價（生效日 '+date+'）'
new=json.dumps(out,ensure_ascii=False,indent=1)+'\n'
try:old=open('prices.json',encoding='utf-8').read()
except Exception:old=''
if new!=old:open('prices.json','w',encoding='utf-8').write(new);print('updated',out)
else:print('no change')
