# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
import psycopg2
from itemadapter import ItemAdapter
import re

class CartscraperPipeline:
    def process_item(self, item, spider):

        adapter = ItemAdapter(item)

        if len(adapter['ebay_prices']) > 2:
            adapter['ebay_prices'] = adapter['ebay_prices'][2:] 
        else:
            adapter['ebay_prices'] = []

        v_price_raw = adapter.get('vinted_price')
        clean_text = v_price_raw.replace('\xa0', '').replace(' ', '')
        match = re.search(r'(\d+(?:[.,]\d+)?)', clean_text)
        adapter['vinted_price'] = float(match.group(1).replace(',', '.'))

        cleaned_ebay_list = []
        for price_str in adapter['ebay_prices']:
            clean_text = price_str.replace('\xa0', '').replace(' ', '')
            match = re.search(r'(\d+(?:[.,]\d+)?)', clean_text)
            if match:
                val = float(match.group(1).replace(',', '.'))
                cleaned_ebay_list.append(val)

        adapter['ebay_prices'] = cleaned_ebay_list

        if len(adapter['ebay_prices']) > 0:
            adapter['avg_ebay_price'] = round(sum(adapter['ebay_prices'])/len(adapter['ebay_prices']), 2)
        else:
            adapter['avg_ebay_price'] = None
        return item

class PostgresPipeline:
    
    def open_spider(self, spider):
        hostname = spider.settings.get('DB_HOST')
        username = spider.settings.get('DB_USER')
        password = spider.settings.get('DB_PASS')
        database = spider.settings.get('DB_NAME')
        port = spider.settings.get('DB_PORT')

        self.connection = psycopg2.connect(
            host=hostname, user=username, password=password, dbname=database, port=port
        )
        self.cur = self.connection.cursor()

        self.cur.execute("""
        CREATE TABLE IF NOT EXISTS card_deals(
            id serial PRIMARY KEY,
            vinted_title TEXT,
            vinted_price FLOAT,
            vinted_url TEXT UNIQUE,
            ebay_avg_price FLOAT,
            ebay_url TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        self.connection.commit()

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)

        try:
            self.cur.execute("""
            INSERT INTO card_deals (vinted_title, vinted_price, vinted_url, ebay_avg_price, ebay_url)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (vinted_url) DO NOTHING
            """, (
                adapter.get('vinted_title'),
                adapter.get('vinted_price'),
                adapter.get('vinted_url'),
                adapter.get('avg_ebay_price'),
                adapter.get('ebay_url')
            ))
            self.connection.commit()
        except Exception as e:
            spider.logger.error(f"Error while saving into db {e}")
            self.connection.rollback()

        return item

    def close_spider(self, spider):
        self.cur.close()
        self.connection.close()