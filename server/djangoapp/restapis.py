import requests
import json
from requests.auth import HTTPBasicAuth
from .models import CarDealer, DealerReview


def get_request(url, api_key=None, **kwargs):
    try:
        if api_key:
            response = requests.get(
                url,
                params=kwargs,
                headers={'Content-Type': 'application/json'},
                auth=HTTPBasicAuth('apikey', api_key)
            )
        else:
            response = requests.get(url, params=kwargs, headers={'Content-Type': 'application/json'})
        json_data = json.loads(response.text)
        return json_data
    except Exception as e:
        print(f"Network exception: {e}")
        return None


def post_request(url, json_payload, **kwargs):
    try:
        response = requests.post(url, params=kwargs, json=json_payload)
        json_data = json.loads(response.text)
        return json_data
    except Exception as e:
        print(f"Network exception: {e}")
        return None


def get_dealers_from_cf(url, **kwargs):
    results = []
    json_result = get_request(url, **kwargs)
    if json_result:
        dealers = json_result.get("rows", json_result) if isinstance(json_result, dict) else json_result
        for dealer in dealers:
            doc = dealer.get("doc", dealer)
            dealer_obj = CarDealer(
                address=doc.get("address", ""),
                city=doc.get("city", ""),
                full_name=doc.get("full_name", ""),
                id=doc.get("id", 0),
                lat=doc.get("lat", 0),
                long=doc.get("long", 0),
                short_name=doc.get("short_name", ""),
                st=doc.get("st", ""),
                zip=doc.get("zip", ""),
            )
            results.append(dealer_obj)
    return results


def get_dealer_by_id_from_cf(url, dealer_id):
    results = []
    json_result = get_request(url, dealerId=dealer_id)
    if json_result:
        reviews = json_result.get("rows", json_result) if isinstance(json_result, dict) else json_result
        for review in reviews:
            doc = review.get("doc", review)
            review_obj = DealerReview(
                dealership=doc.get("dealership", 0),
                name=doc.get("name", ""),
                purchase=doc.get("purchase", False),
                review=doc.get("review", ""),
                purchase_date=doc.get("purchase_date", ""),
                car_make=doc.get("car_make", ""),
                car_model=doc.get("car_model", ""),
                car_year=doc.get("car_year", ""),
                sentiment=doc.get("sentiment", ""),
                id=doc.get("id", None),
            )
            review_obj.sentiment = analyze_review_sentiments(review_obj.review)
            results.append(review_obj)
    return results


def analyze_review_sentiments(text):
    url = "https://api.us-south.natural-language-understanding.watson.cloud.ibm.com/instances/your-instance-id/v1/analyze"
    api_key = "your-nlu-api-key"
    try:
        response = get_request(
            url,
            api_key=api_key,
            version="2021-08-01",
            text=text,
            features="sentiment",
            return_analyzed_text=True,
        )
        if response and "sentiment" in response:
            return response["sentiment"]["document"]["label"]
    except Exception:
        pass
    return "neutral"
