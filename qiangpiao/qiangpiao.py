from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as ec
driver = webdriver.Firefox()
#半自动化登陆
class TrainSpider(object):
    login_url = "https://kyfw.12306.cn/otn/resources/login.html"
    profile_url ="https://kyfw.12306.cn/otn/view/index.html"
    # 初始化
    def __init__(self,from_station, to_station, train_date):
        self.from_station = from_station
        self.to_station = to_station
        self.train_date = train_date
    
    #登陆
    def login(self):
        driver.get(self.login_url)
        WebDriverWait(driver, 1000).until(
            ec.url_to_be(self.profile_url)
        )
        print("登陆成功")
    #调用
    def run(self):
        self.login()



def start():
    spider=TrainSpider('北京','山东','2025-01-09')
    spider.run()
if __name__ == "__main__":
    start()
