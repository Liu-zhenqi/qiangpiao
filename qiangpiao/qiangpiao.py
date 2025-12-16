from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as ec
import openpyxl
from selenium.webdriver.common.by import By
driver = webdriver.Firefox()
#半自动化登陆
class TrainSpider(object):
    login_url = "https://kyfw.12306.cn/otn/resources/login.html"
    profile_url ="https://kyfw.12306.cn/otn/view/index.html"
    leftTicket='https://kyfw.12306.cn/otn/leftTicket/init?linktypeid=dc'
    # 初始化
    def __init__(self,from_station, to_station, train_date, trains):
        self.from_station = from_station
        self.to_station = to_station
        self.train_date = train_date
        self.station_code=self.init_station_code()
        self.trains = trains
    #登陆
    def login(self):
        driver.get(self.login_url)
        WebDriverWait(driver, 1000).until(
            ec.url_to_be(self.profile_url)
        )
        print("登陆成功")
    def search_ticket(self):
        driver.get(self.leftTicket)

        from_station_input=driver.find_element_by_id('fromStation')
        to_station_input=driver.find_element_by_id('toStation')

        train_date_inpute=driver.find_element_by_id('tain_date')

        from_station_code=self.station_code[self.from_station]
        to_station_code=self.station_code[self.to_station]
        
        #执行js代码
        driver.execute_script('arguments[0].value="%s"'%from_station_code,from_station_input)
        driver.execute_script('arguments[0].value="%s"'%to_station_code,to_station_input)
        driver.execute_script('arguments[0].value="%s"'%self.train_date,train_date_inpute)

        #点击查询按钮
        query_ticket_tag=driver.find_element_by_id('query_ticket')
        query_ticket_tag.click()

        #解析车次
        WebDriverWait(driver, 1000).until(
            ec.presence_of_element_located((By.XPATH, '//tbody[@id="queryLeftTable"]/tr'))
        )
        #筛选
        trains=driver.find_elements_by_xpath('//tbody[@id="queryLeftTable"]/tr[not(@datatran)]')
        is_flag =False
        for train in trains:
            #print(train.text)
            infos=train.text.replace('\n', ' ').split(' ')
            print(infos)
            train_no = infos[0]
            if train_no in self.trains:
                seat_types = self.trains[train_no]
                for seat_type in seat_types:
                    if seat_type == 'O':
                        count = infos[9]
                        if count.isdigit() or count == '有':
                            is_flag = True
                            break
                    elif seat_type == 'M':
                        count = infos[8]
                        if count.isdigit() or count == '有':
                           is_flag=True
                           break

            if is_flag:
                order_btn = train.find_element_by_xpath('.//a[@class="btn72]')
                order_btn.click()
                break


    #调用
    def run(self):
        #1.登录
        self.login()
        #2.与票查询
        self.search_ticket()

    def init_station_code(self):
        wb=openpyxl.load_workbook('车站.xlsl')
        ws=wb.active
        lst=[]
        for row in ws.rows:
            sub_lst=[]
            for cell in row:
                sub_lst.append(cell.value)
            lst.append(sub_lst)
        #print(dict(lst))
        return dict(lst)


def start():
    spider=TrainSpider('北京','山东','2026-01-09',{'D30';['O','M']})
    #spider.run()
    spider.init_station_code()
if __name__ == "__main__":
    start()

