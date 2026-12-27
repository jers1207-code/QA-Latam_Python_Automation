from selenium import webdriver
import helpers
import data
from pages import UrbanRoutesPage
class TestUrbanRoutes:
    @classmethod
    def setup_class(cls):
        # no modificar
        # Revisa que la URL no ha expirado antes de abrir el navegador
        if not helpers.is_url_reachable(data.URBAN_ROUTES_URL):
            raise Exception("Cannot connect to Urban Routes. Check the server is on and still running")
        print("Connected to the Urban Routes server")
        from selenium.webdriver import DesiredCapabilities
        capabilities = DesiredCapabilities.CHROME
        capabilities["goog:loggingPrefs"] = {'performance': 'ALL'}
        cls.driver = webdriver.Chrome()
        cls.driver.implicitly_wait(5)

    def setup_method(self):
        # Cada prueba comienza con un formulario nuevo y usa el mismo navegador.
        self.pages = UrbanRoutesPage(self.driver)
        self.pages.open(data.URBAN_ROUTES_URL)

    def _prepare_comfort_trip(self):
        self.pages.send_route(data.ADDRESS_FROM, data.ADDRESS_TO)
        self.pages.select_comfort()

    def test_set_route(self):
        self.pages.send_route(data.ADDRESS_FROM, data.ADDRESS_TO)

        assert self.pages.obtain_from_address() == data.ADDRESS_FROM
        assert self.pages.obtain_to_address() == data.ADDRESS_TO

    def test_select_plan(self):
        self._prepare_comfort_trip()

        assert self.pages.obtain_selected_plan() == "Comfort"

    def test_fill_phone_number(self):
        self._prepare_comfort_trip()
        self.pages.verify_phone_number(data.PHONE_NUMBER)

        assert self.pages.obtain_phone_number() == data.PHONE_NUMBER

    def test_fill_card(self):
        self._prepare_comfort_trip()
        self.pages.add_card(data.CARD_NUMBER, data.CARD_CODE)

        assert self.pages.obtain_payment_method() == "Tarjeta"

    def test_comment_for_driver(self):
        self._prepare_comfort_trip()
        self.pages.send_driver_comment(data.MESSAGE_FOR_DRIVER)

        assert self.pages.obtain_driver_comment() == data.MESSAGE_FOR_DRIVER

    def test_order_blanket_and_handkerchiefs(self):
        self._prepare_comfort_trip()
        self.pages.enable_blanket_and_handkerchiefs()

        assert self.pages.is_blanket_selected()

    def test_order_ice_creams(self):
        self._prepare_comfort_trip()
        self.pages.order_ice_creams(2)

        assert self.pages.obtain_ice_cream_count() == 2

    def test_car_search_model_appears(self):
        self._prepare_comfort_trip()
        self.pages.verify_phone_number(data.PHONE_NUMBER)
        self.pages.send_driver_comment(data.MESSAGE_FOR_DRIVER)

        assert self.pages.obtain_selected_plan() == "Comfort"
        assert self.pages.obtain_driver_comment() == data.MESSAGE_FOR_DRIVER
        self.pages.order_taxi()
        assert self.pages.is_car_search_modal_visible()

    @classmethod
    def teardown_class(cls):
        cls.driver.quit()
