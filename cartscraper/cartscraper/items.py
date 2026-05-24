# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class CartscraperItem(scrapy.Item):
    # define the fields for your item here like:
    # name = scrapy.Field()
    pass

class FinalCardInfo(scrapy.Item):
    ebay_prices = scrapy.Field()
    ebay_url = scrapy.Field()
    vinted_title = scrapy.Field()
    vinted_price = scrapy.Field()
    vinted_url = scrapy.Field()
    avg_ebay_price = scrapy.Field()

