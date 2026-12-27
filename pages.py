from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

import helpers

class UrbanRoutesPage:
    # Ruta y tarifa
    FROM_LOCATOR = (By.ID, "from")
    TO_LOCATOR = (By.ID, "to")
    CARD_COMFORT = 	(By.XPATH, '//div[contains(text(), "Comfort")]')
    BUTTON_TAXI = 	(By.XPATH, '//button[contains(text(), "Pedir un taxi")]')
    CARD_SELECT = 	(By.XPATH, '//div[@class="tcard active"]//div[@class="tcard-title"]')
    # Teléfono y confirmación por SMS
    BUTTON_PHONE = (By.XPATH, '//div[@class="np-button"]//div[contains(text(), "Número de teléfono")]')
    PHONE_NUMBER = (By.ID, 'phone')
    SELECTOR_NEXT = (By.CSS_SELECTOR, '.full')
    CODE_SMS =  (By.ID, 'code')
    BUTTON_CONFIRM = (By.XPATH, '//button[contains(text(), "Confirmar")]')
    FORM_PHONE = (By.CLASS_NAME, 'np-text')
    # Metodo de pago
    BUTTON_PAY_METHOD= (By.XPATH,'//div[@class="pp-button filled"]//div[contains(text(), "Método de pago")]')
    BUTTON_ADD_CARD= 	(By.XPATH, '//div[contains(text(), "Agregar tarjeta")]')
    CARD_NUMBER = (By.ID, 'number')
    CARD_CODE = 	(By.XPATH, '//input[@class="card-input" and @id="code"]')
    BUTTON_CONFIRM_CARD = (By.XPATH, '//button[contains(text(), "Agregar")]')
    CLOSE_PAY_METHOD = 	(By.XPATH,'//div[@class="payment-picker open"]//button[@class="close-button section-close"]')
    FORM_PAY_METHOD = (By.CLASS_NAME, 'pp-value-text')
    # Comentarios y extras
    INSERT_COMMENT = (By.ID, 'comment')
    BUTTON_ADD_BLANKET = (By.CLASS_NAME, 'switch')
    STATUS_ADD_BLANKET = (By.CLASS_NAME, 'switch-input')
    BUTTON_ADD_ICE_CREAM = (By.CLASS_NAME, 'counter-plus')
    AMOUNT_ICE_CREAM = (By.CLASS_NAME, 'counter-value')
    BUTTON_ORDER_TAXI = (By.CLASS_NAME, 'smart-button-wrapper')
    MODE_SEARCH_CAR = (By.CLASS_NAME, 'order-body')

    def __init__(self,driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout=7)
        pass

    def search_element(self, locator):
        """Consulta un elemento que ya está en el formulario."""
        return self.driver.find_element(*locator)

    def _clickable(self, locator):
        return self.wait.until(EC.element_to_be_clickable(locator))

    def _click(self, locator):
        self._clickable(locator).click()

    def open(self, url):
        self.driver.get(url)

    def _fill(self, locator, value):
        field = self._clickable(locator)
        field.clear()
        field.send_keys(value)
        return field
    def send_route(self, address_from, address_to):
        self._fill(self.FROM_LOCATOR, address_from)
        self._fill(self.TO_LOCATOR, address_to).send_keys(Keys.TAB)

    def obtain_from_address(self):
        return self.search_element(self.FROM_LOCATOR).get_attribute("value")

    def obtain_to_address(self):
        return self.search_element(self.TO_LOCATOR).get_attribute("value")

    def select_comfort(self):
        self._click(self.BUTTON_TAXI)
        self._click(self.CARD_COMFORT)
        self.wait.until(EC.text_to_be_present_in_element(self.CARD_SELECT, "Comfort"))

    def obtain_selected_plan(self):
        return self.search_element(self.CARD_SELECT).text.strip()

    def verify_phone_number(self, phone_number):
        self._click(self.BUTTON_PHONE)
        self._fill(self.PHONE_NUMBER, phone_number)
        # Descartar eventos de red anteriores antes de pedir un SMS nuevo.
        self.driver.get_log("performance")
        self._click(self.SELECTOR_NEXT)

        # Los dos formularios usan id="code". Solo el campo del SMS está visible.
        sms_field = self.wait.until(EC.visibility_of_any_elements_located(self.CODE_SMS))[0]
        sms_field.send_keys(helpers.retrieve_phone_code(self.driver))
        self._click(self.BUTTON_CONFIRM)
        self.wait.until(EC.text_to_be_present_in_element(self.FORM_PHONE, phone_number))

    def obtain_phone_number(self):
        return self.search_element(self.FORM_PHONE).text.strip()

    def add_card(self, number, code):
        self._click(self.BUTTON_PAY_METHOD)
        self._click(self.BUTTON_ADD_CARD)
        self._fill(self.CARD_NUMBER, number)
        self._fill(self.CARD_CODE, code).send_keys(Keys.TAB)
        self._click(self.BUTTON_CONFIRM_CARD)
        self.wait.until(EC.invisibility_of_element_located(self.CARD_NUMBER))
        self._click(self.CLOSE_PAY_METHOD)
        self.wait.until(EC.text_to_be_present_in_element(self.FORM_PAY_METHOD, "Tarjeta"))

    def obtain_payment_method(self):
        return self.search_element(self.FORM_PAY_METHOD).text.strip()

    def send_driver_comment(self, message):
        self._fill(self.INSERT_COMMENT, message).send_keys(Keys.TAB)

    def obtain_driver_comment(self):
        return self.search_element(self.INSERT_COMMENT).get_attribute("value")

    def enable_blanket_and_handkerchiefs(self):
        if not self.is_blanket_selected():
            self._click(self.BUTTON_ADD_BLANKET)

    def is_blanket_selected(self):
        return self.search_element(self.STATUS_ADD_BLANKET).is_selected()

    def order_ice_creams(self, quantity):
        for j in range(quantity):
            self._click(self.BUTTON_ADD_ICE_CREAM)

    def obtain_ice_cream_count(self):
        return int(self.search_element(self.AMOUNT_ICE_CREAM).text)

    def order_taxi(self):
        self._click(self.BUTTON_ORDER_TAXI)

    def is_car_search_modal_visible(self):
        modal = self.wait.until(EC.visibility_of_element_located(self.MODE_SEARCH_CAR))
        return modal.is_displayed()