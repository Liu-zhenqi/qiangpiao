#用于爬取车站代号
import requests
import re
import openpyxl
def get_station():
    url='https://kyfw.12306.cn/otn/resources/js/framework/station_name.js?station_version=1.9359'
    headers={"User-Agent": "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:145.0) Gecko/20100101 Firefox/145.0"}
    resp=requests.get(url,headers=headers)
    resp.encoding='utf-8'
    #print(resp.text)
    stations=re.findall('([\u4e00-\u9fa5]+)\|([A-Z]+)',resp.text)
    #print(stations)
    return stations
def save(lst):
    wb=openpyxl.Workbook()
    ws=wb.active
    for item in lst:
        ws.append(item)
    wb.save('车站.xlsx')


if __name__ =='__main__':
    lst=get_station()
    save(lst)