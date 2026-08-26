import requests
import os
from dotenv import load_dotenv
load_dotenv()


class SoapApi:
    def __init__(self):
        self.url = os.getenv("SOAP_URL")
        self.headers = {
            "Content-Type": "text/xml;charset=UTF-8",
            "SOAPAction": os.getenv("SOAP_ACTION"),
        }

    def execute_xml_query(self, xml_query: str):

        if not self.url:
            raise ValueError("SOAP_URL environment variable is not set")

        if not xml_query:
            raise ValueError('xml query is empty')

        return requests.post(self.url, data=xml_query, headers=self.headers, timeout=30)
