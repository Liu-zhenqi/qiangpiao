from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.ui import Select
from selenium.common.exceptions import NoSuchElementException,ElementNotVisibleException
import openpyxl
from selenium.webdriver.common.by import By
driver = webdriver.Firefox()
#半自动化登陆
class TrainSpider(object):
    login_url = "https://kyfw.12306.cn/otn/resources/login.html"
    profile_url ="https://kyfw.12306.cn/otn/view/index.html"
    leftTicket='https://kyfw.12306.cn/otn/leftTicket/init?linktypeid=dc'
    confirm_url='https://kyfw.12306.cn/otn/confirmPassenger/initDc'
    # 初始化
    def __init__(self,from_station, to_station, train_date, trains,passenger_name_list):
        self.from_station = from_station
        self.to_station = to_station
        self.train_date = train_date
        self.station_code=self.init_station_code()
        self.trains = trains
        self.passenger_name_list=passenger_name_list
        self.selectd_no=None
        self.selectd_seat=None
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
                self.selectd_no=train_no
                order_btn = train.find_element_by_xpath('.//a[@class="btn72]')
                order_btn.click()
                break

    def confirm(self):
        WebDriverWait(driver,1000).until(
            ec.url_to_be(self.confirm_url)
        )
        WebDriverWait(driver,1000).until(
            ec.presence_of_element_located((By.XPATH,'//ul[@id="normal_passenger_id"]/li/label'))
        )
        passengers=driver.find_elements_by_xpath('//ul[@id="normal_passenger_id"]/li/label')
        for passenger in passengers:
            name=passenger.text
            if name in self.passenger_name_list:
                passenger.click()
        seat_select=Select(driver.find_element_by_id('seatType_1'))
        seat_types=self.trains[self.selectd_no]
        for seat_type in seat_types:
            try:
                seat_select.select_by_value(seat_type)
                self.selectd_seat=seat_type
            except NoSuchElementException:
                continue
            else:
                break
        WebDriverWait(driver,1000).until(
            ec.element_to_be_clickable((By.ID,'submitOrder_id'))
        )
        submit_btn=driver.find_element_by_id('submitOrder_id')
        submit_btn.click()

        WebDriverWait(driver,1000).until(
            ec.presence_of_all_elements_located((By.CLASS_NAME,'dhtmlx_window_active'))
        )
        WebDriverWait(driver,1000).until(
            ec.element_to_be_clickable((By.ID,'qr_submit_id'))
        )
        submit_btn=driver.find_element_by_id('qr_submit_id')
        while submit_btn:
            try:
                submit_btn.click()
                submit_btn=driver.find_element_by_id('qr_submit_id')
            except ElementNotVisibleException:
                break
        print(f'抢到了[self.selected_no]的[self.selected_seat]')

    #调用
    def run(self):
        #1.登录
        self.login()
        #2.与票查询
        self.search_ticket()
        #3.确认乘车人和订单
        self.confirm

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
    spider=TrainSpider('北京','山东','2026-01-09',{'D30':['O','M']},['朱俊泽'])
    #spider.run()
    spider.init_station_code()
if __name__ == "__main__":
    start()

