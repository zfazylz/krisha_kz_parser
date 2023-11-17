from decimal import Decimal

from bs4 import BeautifulSoup


def krisha_bs4_parser(html_text):
    soup = BeautifulSoup(html_text, 'html.parser')
    title = soup.title.text

    price = soup.find('p', class_='service-info__price').get_text()
    if price:
        price = price.replace('\xa0', ' ').strip().replace(' 〒', '').replace(' ', '')
        price = ''.join(i for i in price if i.isdecimal())
        price = Decimal(price)

    attributes_div = soup.find('div', class_='attributes')

    attributes = {}
    # Extract and print information from each attributes__item
    for attributes_item in attributes_div.find_all('div', class_='attributes__item'):
        item_label = attributes_item.find('span', class_='attributes__item-label').text.strip()
        item_value = attributes_item.find('span', class_='attributes__item-value').text.strip()
        attributes[item_label] = item_value
    return {
        'title': title,
        'price': price,
        'attributes': attributes,
    }
