from decimal import Decimal

from lxml import html


def krisha_lxml_parser(html_text):
    doc = html.fromstring(html_text)

    title = doc.find(".//title").text

    price_element = doc.find(".//p[@class='service-info__price']")
    price = None
    if price_element is not None:
        price_text = price_element.text_content().replace('\xa0', ' ').strip().replace(' 〒', '').replace(' ', '')
        price = Decimal(''.join(i for i in price_text if i.isdecimal()))

    attributes_div = doc.find(".//div[@class='attributes']")
    attributes = {}
    if attributes_div is not None:
        for attributes_item in attributes_div.xpath(".//div[contains(@class, 'attributes__item')]"):
            item_label = attributes_item.findtext(".//span[@class='attributes__item-label']").strip()
            if item_label == 'Город':
                item_value = attributes_item.findtext(".//span[@class='attributes__item-value attributes__item-value--is-address']").strip()
            else:
                item_value = attributes_item.findtext(".//span[@class='attributes__item-value ']").strip()
            attributes[item_label] = item_value

    return {
        'title': title,
        'price': price,
        'attributes': attributes,
    }
