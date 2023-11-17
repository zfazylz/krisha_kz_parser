import asyncio
import datetime

import aiohttp

from krisha_kz_parser.krisha_parser.parser.lxml_parser import krisha_lxml_parser

HEADERS = {
    "cookie": "krssid=c44bd172vln7go8f2g01e27hf5; krishauid=bf1b62b50549de8ba3030c0c9839d120ce48c118; _gid=GA1.2.1700313366.1700229565; ssaid=844fede0-8551-11ee-9d96-1333369695b7; _ym_uid=1700229566740280591; _ym_d=1700229566; kr_cdn_host=//alakt-kz.kcdn.online; _ym_isad=2; _ym_visorc=b; ksq_region=2; hist_region=2; _gcl_au=1.1.666592453.1700229568; _ga=GA1.3.1216403724.1700229565; _gid=GA1.3.1700313366.1700229565; _fbp=fb.1.1700229568618.1589595135; _tt_enable_cookie=1; _ttp=jVVPSgjBEu1J57RhKV1FUKrIiyI; __gads=ID=6eef159945920e61:T=1700229931:RT=1700229931:S=ALNI_MZQtPqigfidTDll6oG76hxK5MIiRA; __gpi=UID=00000cca55f33c7d:T=1700229931:RT=1700229931:S=ALNI_MYIxH1At2Fg6S1taVUNwixFBMdJxA; tutorial=%7B%22add-note%22%3A%22viewed%22%2C%22advPage%22%3A%22viewed%22%7D; _ga=GA1.2.1216403724.1700229565; __tld__=null; _gat=1; _gat_UA-20095530-1=1; _ga_6YZLS7YDS7=GS1.1.1700229565.1.1.1700230028.33.0.0",
    "authority": "m.krisha.kz",
    "accept": "application/json, text/plain, */*",
    "accept-language": "en-AU,en;q=0.9",
    "dnt": "1",
    "referer": "https://m.krisha.kz/map/prodazha/kvartiry/almaty/?das[live.rooms][0]=1&zoom=18&lat=43.24089&lon=76.92952&areas=p43.252066,76.981565,43.275149,76.942426,43.279163,76.922513,43.278160,76.899167,43.272139,76.881314,43.262605,76.868955,43.225962,76.858655,43.206878,76.887494,43.205371,76.935559,43.229476,76.965772,43.261602,76.974698,43.252066,76.981565",
    "sec-ch-ua": "\"Google Chrome\";v=\"119\", \"Chromium\";v=\"119\", \"Not?A_Brand\";v=\"24\"",
    "sec-ch-ua-mobile": "?1",
    "sec-ch-ua-platform": "\"Android\"",
    "sec-fetch-dest": "empty",
    "sec-fetch-mode": "cors",
    "sec-fetch-site": "same-origin",
    "user-agent": "Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Mobile Safari/537.36",
    "x-requested-with": "XMLHttpRequest"
}


async def search(session, page):
    url = "https://m.krisha.kz/a/ajax-map-cluster/map/prodazha/kvartiry/almaty"

    params = {
        "das\\[live.rooms\\]\\[0\\]": "1",
        "bounds": "43.256287,76.835229,43.203769,76.977205",
        "page": page
    }

    async with session.get(url, headers=HEADERS, params=params) as response:
        if response.ok:
            return (await response.json())["ids"]


async def get_ad(session, ad_id):
    url = f"https://m.krisha.kz/a/show/{ad_id}"

    async with session.get(url, headers=HEADERS) as response:
        if response.ok:
            return await response.text()


def parse_ad(html_text):
    try:
        # return krisha_bs4_parser(html_text)
        return krisha_lxml_parser(html_text)
    except:
        print('Error in parse_ad', html_text)
        raise


async def pipelined_parser(session: aiohttp.ClientSession, page: int):
    ids = await search(session, page)
    while not ids:
        ids = await search(session, page)
    page_data = []
    for ad_id in ids:
        response_html = await get_ad(session, ad_id)
        while not response_html:
            response_html = await get_ad(session, ad_id)
        data = parse_ad(response_html)
        page_data.append(data)
    return page_data


async def main_pipeline():
    async with aiohttp.ClientSession() as session:
        tasks = [pipelined_parser(session, i) for i in range(1, 100)]
        ad_responses = await asyncio.gather(*tasks)
        print(ad_responses)


async def main():
    ids = []
    async with aiohttp.ClientSession() as session:
        start_time_ = datetime.datetime.now()
        for i in range(1, 2):
            ids += await search(session, i)
        pages_collected_time_ = datetime.datetime.now()
        tasks = [get_ad(session, ad_id) for ad_id in ids]
        ad_responses = await asyncio.gather(*tasks)
        ads_collected_time_ = datetime.datetime.now()

        ad_data_list = [parse_ad(response_text) for response_text in ad_responses if response_text]


if __name__ == "__main__":
    start_time = datetime.datetime.now()
    asyncio.run(main_pipeline())
    # asyncio.run(main())
    print(f"FINISHED IN {datetime.datetime.now() - start_time}")

"""
BS4

        pages_collected_time_ - start_time_ =datetime.timedelta(seconds=7, microseconds=252195)
        ads_collected_time_ - pages_collected_time_ =datetime.timedelta(seconds=27, microseconds=781076)

Ads collected: 990
Ads parsed: 990
FINISHED IN 0:00:43.056539


LXML:
        ads_parsed_time_ - ads_collected_time_ =datetime.timedelta(seconds=1, microseconds=356454)
        ads_parsed_time_ - ads_collected_time_ =datetime.timedelta(seconds=1, microseconds=323533)
        ads_parsed_time_ - ads_collected_time_ =datetime.timedelta(seconds=1, microseconds=312354)


BS4:
        ads_parsed_time_ - ads_collected_time_ =datetime.timedelta(seconds=8, microseconds=39116)

"""
