import scrapy
from urllib.parse import urlencode
from ..items import FinalCardInfo

class CartsSpider(scrapy.Spider):
    name = "carts"
    allowed_domains = ["www.vinted.pl", "www.ebay.pl", "scrapeops.io"]
    start_urls = ["https://www.vinted.pl/catalog?search_text=pokemon+psa"]

    def parse(self, response):
        carts = response.css('.feed-grid__item')
        for cart in carts:
            cart_url = cart.css('.new-item-box__overlay.new-item-box__overlay--clickable::attr(href)').get()
            yield response.follow(cart_url, callback=self.parse_cart)
        
        next_page = response.xpath('//a[@data-testid="catalog-pagination--next-page"]/@href').get()
        if next_page is not None:
            next_page_url = 'https://www.vinted.pl' + next_page
            yield response.follow(next_page_url, callback=self.parse)

    def parse_cart(self, response):
        vinted_data = {
            'title': response.xpath('//h1[contains(@class, "web_ui__Text__title")]/text()').get(),
            'price': response.xpath('//div[@class="details-list--pricing"]//p[contains(@class, "subtitle")]/text()').get(),
            'url': response.url
        }

        params = {
                '_nkw': vinted_data['title'],
                'LH_Sold': 1,
                'rt': 'nc'
            }

        _nkw = vinted_data['title']

        ebay_url = "https://www.ebay.pl/sch/i.html?" + urlencode(params)

        yield response.follow(ebay_url, callback=self.parse_ebay, cb_kwargs = {'vinted_data': vinted_data})

    def parse_ebay(self, response, vinted_data):
        item = FinalCardInfo()
        cards = response.xpath("//li[contains(@class, 's-card')]")
        prices = []
        for card in cards[:7]:
            price = card.xpath(".//span[contains(@class, 's-card__price')]/text()").get()
            prices.append(price)

        item['ebay_prices'] = prices
        item['ebay_url'] = response.url
        item['vinted_title'] = vinted_data['title']
        item['vinted_price'] = vinted_data['price']
        item['vinted_url'] = vinted_data['url']

        yield item