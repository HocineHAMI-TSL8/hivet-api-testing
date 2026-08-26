import os
import html
import xml.etree.ElementTree as ET

CUSTOMER_CONFIG = [
    {"source": "shortName", "target": "shortName"},
    {"source": "fullName", "target": "fullName"},
    {"source": "country", "target": "country"},
    {"source": "branch", "target": "branch"},
    {"source": "department", "target": "department"},
    {"source": "customerStatus", "target": "customerStatus"},
    {"source": "customerDescription", "target": "customerDescription"},
    {"source": "expenseCode", "target": "expenseCode"},
    {"source": "primarySIC", "target": "primarySIC"},
    {"source": "sicCountryCode", "target": "sicCountryCode"},
    {"source": "treasuryReportingAreaCode", "target": "treasuryReportingAreaCode"},
    {"source": "brokerIndicator", "target": "brokerIndicator"},
    {"source": "majorUnderwriterIndicator", "target": "majorUnderwriterIndicator"},
    {"source": "restrictedIndicator", "target": "restrictedIndicator"},
    {"source": "specialLoanIndicator", "target": "specialLoanIndicator"},
    {"source": "craIndicator", "target": "craIndicator"},
    {
        "type": "object",
        "source": "CCLegalAddress",
        "target": "CCLegalAddress",
        "children": [
            {"source": "addressLine1", "target": "addressLine1"},
            {"source": "city", "target": "city"},
            {"source": "zipCode", "target": "zipCode"},
            {"source": "country", "target": "country"},
            {"source": "treasuryReportingAreaCode", "target": "treasuryReportingAreaCode"}

        ],
    },
    {
        "type": "list",
        "source": "CCAlias",
        "target": "CCAlias",
        "children": [
            {"source": "aliasType", "target": "aliasType"},
            {"source": "aliasValue", "target": "aliasValue"},
        ],
    },
    {
        "type": "list",
        "source": "CCContact",
        "target": "CCContact",
        "children": [
            {"source": "contactRef", "target": "contactRef"},
            {"source": "nameFirst", "target": "nameFirst"},
            {"source": "nameLast", "target": "nameLast"},
            {"source": "languageCode", "target": "languageCode"},
            {"source": "defaultIndicator", "target": "defaultIndicator"},
            {"source": "primaryPurposeCode", "target": "primaryPurposeCode"},
            {"source": "fees", "target": "fees"},
            {"source": "primaryPhone", "target": "primaryPhone"},
            {"source": "interest", "target": "interest"},
            {"source": "principal", "target": "principal"},
            {"source": "sblc", "target": "sblc"},
            {"source": "loan", "target": "loan"},
            {
                "type": "list",
                "source": "CCNoticeMethod",
                "target": "CCNoticeMethod",
                "children": [
                    {"source": "noticeMethodCode", "target": "noticeMethodCode"},
                    {"source": "emailAddress", "target": "emailAddress"},
                ],
            },
        ],
    },
]

RMI_CONFIG = [
    {"source": "description", "target": "description"},
    {"source": "currency", "target": "currency"},
    {"source": "remittanceMethod", "target": "remittanceMethod"},
    {"source": "approvalIndicator", "target": "approvalIndicator"},
    {"source": "autoDoIt", "target": "autoDoIt"},
    {"source": "default", "target": "default"},
    {"source": "feesIndicator", "target": "feesIndicator"},
    {"source": "incomingTransferIndicator", "target": "incomingTransferIndicator"},
    {"source": "interestIndicator", "target": "interestIndicator"},
    {"source": "loanProductIndicator", "target": "loanProductIndicator"},
    {"source": "outgoingTransferIndicator", "target": "outgoingTransferIndicator"},
    {"source": "principalIndicator", "target": "principalIndicator"},
    {"source": "sblcProductIndicator", "target": "sblcProductIndicator"},
    {"source": "simplifiedInstructionIndicator", "target": "simplifiedInstructionIndicator"},
    {"source": "ddaAccountName", "target": "ddaAccountName"},
    {
        "type": "list",
        "source": "IMTRemittanceInstructionMessage",
        "target": "IMTRemittanceInstructionMessage",
        "children": [
            {"source": "swiftMessageType", "target": "swiftMessageType"},
            {"source": "bankOperationCode", "target": "bankOperationCode"},
            {"source": "useSendersCorrespondentForReceiver", "target": "useSendersCorrespondentForReceiver"},
            {"source": "detailsOfChargesCode", "target": "detailsOfChargesCode"},
            {
                "type": "list",
                "source": "SwiftRole",
                "target": "SwiftRole",
                "children": [
                    {"source": "roleTypeCode", "target": "roleTypeCode"},
                    {"source": "swiftId", "target": "swiftId"},
                    {"source": "description", "target": "description"},
                ],
            },
        ],
    },
]


def apply_mapping(parent, data, config):
    def set_attr(elem, key, value):
        if value is not None:
            elem.set(key, str(value))

    for rule in config:
        source = rule.get("source")
        target = rule.get("target")
        node_type = rule.get("type", "attribute")

        if node_type == "attribute":
            value = data.get(source)
            if value is not None:
                set_attr(parent, target, value)
        elif node_type == "object":
            sub_data = data.get(source)
            if sub_data:
                child = ET.SubElement(parent, target, {"version": "1.0"})
                apply_mapping(child, sub_data, rule.get("children", []))
        elif node_type == "list":
            items = data.get(source, [])
            for item in items:
                child = ET.SubElement(parent, target, {"version": "1.0"})
                apply_mapping(child, item, rule.get("children", []))
        elif node_type == "constant":
            set_attr(parent, target, rule.get("value"))

    return parent


def build_customer_xml(data):
    envelope = ET.Element("soap:Envelope", {
        "xmlns:soap": "http://www.w3.org/2003/05/soap-envelope",
        "xmlns:api": "http://api.ws.liq.misys.com/",
    })
    ET.SubElement(envelope, "soap:Header")
    body = ET.SubElement(envelope, "soap:Body")
    exec_node = ET.SubElement(body, "api:executeCreateConsolidatedCustomer")
    root = ET.SubElement(exec_node, "CreateConsolidatedCustomer", {"version": "1.0"})
    apply_mapping(root, data, CUSTOMER_CONFIG)
    return ET.tostring(envelope, encoding="unicode")


def build_rmi_xml(data, cust_internal_id):
    envelope = ET.Element("soap:Envelope", {
        "xmlns:soap": "http://www.w3.org/2003/05/soap-envelope",
        "xmlns:api": "http://api.ws.liq.misys.com/",
    })
    ET.SubElement(envelope, "soap:Header")
    body = ET.SubElement(envelope, "soap:Body")
    exec_node = ET.SubElement(body, "api:executeInsertCustomerRemittanceInstructionLocation")
    for rmi in data.get("RemittanceInstruction", []):
        root = ET.SubElement(exec_node, "InsertCustomerRemittanceInstruction", {"version": "1.0"})
        root.set("custInternalId", cust_internal_id)
        apply_mapping(root, rmi, RMI_CONFIG)
    return ET.tostring(envelope, encoding="unicode")


def build_update_customer_location_xml(cust_internal_id, liq_data):
    mappings = (
        liq_data[["contactId", "locationId"]]
        .drop_duplicates(subset=["contactId"], keep="first")
        .to_dict(orient="records")
    )
    envelope = ET.Element("soap:Envelope", {
        "xmlns:soap": "http://www.w3.org/2003/05/soap-envelope",
        "xmlns:api": "http://api.ws.liq.misys.com/",
    })
    ET.SubElement(envelope, "soap:Header")
    body = ET.SubElement(envelope, "soap:Body")
    exec_node = ET.SubElement(body, "api:executeUpdateCustomerLocation")
    for item in mappings:
        location_id = item.get("locationId")
        contact_id = item.get("contactId")
        if not location_id or not contact_id:
            continue
        ET.SubElement(exec_node, "UpdateCustomerLocation", {
            "custInternalId": cust_internal_id,
            "locationId": location_id,
            "contactId": contact_id,
            "version": "1.0",
        })
    return ET.tostring(envelope, encoding="unicode")


def build_update_conso_customer_xml(
    customer_internal_id: str,
    payload: dict,
    rmi_ids: list[str],
    contact_mapping: dict[str, str]
) -> str:

    envelope = ET.Element("soap:Envelope", {
        "xmlns:soap": "http://www.w3.org/2003/05/soap-envelope",
        "xmlns:api": "http://api.ws.liq.misys.com/",
    })

    ET.SubElement(envelope, "soap:Header")
    body = ET.SubElement(envelope, "soap:Body")

    exec_node = ET.SubElement(
        body,
        "api:executeUpdateConsolidatedCustomer"
    )

    root = ET.SubElement(exec_node, "UpdateConsolidatedCustomer", {
        "customerInternalId": customer_internal_id,
        "version": "1.0",
    })

    # -------------------------
    # PROFILES
    # -------------------------
    for profile in payload.get("CCProfile", []):

        profile_elem = ET.SubElement(root, "CCProfile", {
            "profileType": profile.get("profileType"),
            "version": "1.0",
        })

        for loc in profile.get("CCLocation", []):

            location_elem = ET.SubElement(profile_elem, "CCLocation", {
                "locationCode": loc.get("locationCode"),
                "completedIndicator": loc.get("completedIndicator", "Y"),
                "version": "1.0",
            })

            # Attach ALL RMIs at location level
            for rmi_id in rmi_ids:
                ET.SubElement(location_elem, "CCRemittanceInstructionRef", {
                    "remittanceInstructionId": rmi_id,
                    "version": "1.0",
                })

            # -------------------------
            # SERVICING GROUPS
            # -------------------------
            for sg in loc.get("CCServicingGroup", []):

                sg_elem = ET.SubElement(location_elem, "CCServicingGroup", {
                    "alias": sg.get("alias"),
                    "version": "1.0",
                })

                # CONTACT LINKS (critical part you showed)
                for assoc in sg.get("CCSGContactAssoc", []):

                    contact_ref = assoc.get("contactRef")
                    contact_id = contact_mapping.get(contact_ref)

                    if not contact_id:
                        continue

                    ET.SubElement(sg_elem, "CCSGContactAssoc", {
                        "contactId": contact_id,
                        "version": "1.0",
                    })

                # SG ↔ RMI links
                for rmi_id in rmi_ids:
                    ET.SubElement(sg_elem, "CCSGRemittanceInstructionAssoc", {
                        "remittanceInstructionId": rmi_id,
                        "markRIStandardIndicator": "N",
                        "version": "1.0",
                    })

    return ET.tostring(envelope, encoding="unicode")


if __name__ == "__main__":
    import queries.sql_queries as sq
    from utils.const import SERVER, DATABASE
    from dotenv import load_dotenv
    from custom_api.liq_db import LiqDB

    load_dotenv()

    _test_data = {
      "shortName": "SN_TC_DEMO_BORLEN_03A",
      "fullName": "TC_Demo_Bor_03A",
      "country": "GB",
      "branch": "KROLO",
      "department": "KROLO",
      "customerStatus": "ACT",
      "customerDescription": "DBA",
      "treasuryReportingAreaCode": "GB",
      "expenseCode": "KRO_LO",
      "legalCode": None,
      "primarySIC": "70100",
      "sicCountryCode": "GB",
      "prospectCode": None,
      "language": None,
      "masterAccountCode": None,
      "noticeTypePreference": None,
      "brokerIndicator": "Y",
      "craIndicator": "N",
      "restrictedIndicator": "N",
      "specialLoanIndicator": "N",
      "majorUnderwriterIndicator": "N",
      "thirdPartyRecipientProfileOnlyIndicator": "N",
      "CCLegalAddress": {
        "addressLine1": "Addr_TC_Demo_Bor_03",
        "addressLine2": "new street",
        "city": "Luton",
        "zipCode": "1000",
        "country": "GB",
        "treasuryReportingAreaCode": "GB"
      },
      "CCAlias": [
        {
          "aliasType": "KRL",
          "aliasValue": "KRL_DEMO_BOR_03A"
        }
      ],
      "CCMISCode": [
        {
          "type": "KRLC",
          "value": "KRLCMIS_Demo_Bor_03"
        },
        {
          "type": "MEIID",
          "value": "MEIID_xxxxx_07"
        }
      ],
      "CCPersonnelAssignment": [],
      "CCCustomerComment": [],
      "CCExternalRiskRating": [],
      "CCInternalRiskRating": [],
      "CCAdditionalField": [],
      "CCCountry": [],
      "CCSecondarySIC": [],
      "CCContact": [
        {
          "_blocked": {
            "locationId": "BLOCKED. Enter contact-location links on CCLocation.contactRefs instead."
          },
          "contactRef": "CT_CONTACT_LOC_L",
          "nameFirst": "Contact_Loc_L",
          "nameLast": "Demo_Bor_03",
          "languageCode": "EN",
          "primaryPurposeCode": "SALES",
          "defaultIndicator": "Y",
          "inactiveIndicator": "N",
          "loan": "Y",
          "fees": "N",
          "interest": "Y",
          "principal": "Y",
          "sblc": "Y",
          "CCNoticeMethod": [
            {
              "noticeMethodCode": "EMAIL",
              "emailAddress": "Contact_Loc_L@Demo_Bor_03.com",
              "preferredIndicator": "Y"
            }
          ],
          "CCSecondaryPurpose": []
        }
      ],
      "RemittanceInstruction": [
        {
          "rmiRef": "RMI_01",
          "description": "IMT_LOC_L_BORR_03",
          "remittanceMethod": "IMT",
          "currency": "EUR",
          "approvalIndicator": "N",
          "autoDoIt": "Y",
          "default": "Y",
          "feesIndicator": "Y",
          "interestIndicator": "Y",
          "incomingTransferIndicator": "Y",
          "loanProductIndicator": "Y",
          "outgoingTransferIndicator": "Y",
          "principalIndicator": "Y",
          "sblcProductIndicator": "Y",
          "simplifiedInstructionIndicator": "N",
          "beneficiaryAccount": "1231659999",
          "ddaAccountName": "AccNme_Loc_L_BORR_03",
          "statusCode": "AWSTA",
          "IMTRemittanceInstructionMessage": [
            {
              "swiftMessageType": "MT103",
              "bankOperationCode": "CRED",
              "useSendersCorrespondentForReceiver": "Y",
              "detailsOfChargesCode": "BEN",
              "SwiftRole": [
                {
                  "roleTypeCode": "BENCR",
                  "swiftId": "INGPSGSGXXX"
                },
                {
                  "roleTypeCode": "ORCSR",
                  "description": "TC Demo Bor 03"
                }
              ]
            }
          ]
        }
      ],
      "CCProfile": [
        {
          "profileType": "BORR",
          "CCLocation": [
            {
              "locationCode": "L",
              "completedIndicator": "Y",
              "subjectToVATIndicator": "N",
              "watchfulAccountIndicator": "N",
              "CCAddress": [],
              "CCFax": [],
              "CCServicingGroup": [
                {
                  "alias": "CD",
                  "name": "DEMO_BOR_03",
                  "markSGStandardIndicator": "N",
                  "inactiveIndicator": "N",
                  "CCSGContactAssoc": [
                    {
                      "contactRef": "CT_CONTACT_LOC_L"
                    }
                  ],
                  "CCSGRemittanceInstructionAssoc": []
                }
              ]
            }
          ]
        },
        {
          "profileType": "INVR",
          "CCLocation": [
            {
              "locationCode": "LUT",
              "completedIndicator": "N",
              "subjectToVATIndicator": "N",
              "watchfulAccountIndicator": "N",
              "CCAddress": [],
              "CCFax": [],
              "CCServicingGroup": []
            }
          ]
        }
      ]
    }

    customer_xml = build_customer_xml(_test_data)
    xml_string = html.unescape(customer_xml)
    _root = ET.fromstring(xml_string)
    _cust_elem = _root.find(".//CreateConsolidatedCustomer")
    full_name = _cust_elem.attrib["fullName"]

    with LiqDB(server=SERVER, database=DATABASE,
               login=os.getenv("LIQ_LOGIN"),
               password=os.getenv("LIQ_PASSWORD")) as liq_db:
        _cust_df = liq_db.execute(sq.customer_query, params=(full_name,))
    custid = _cust_df.iloc[0, 0]

    with LiqDB(server=SERVER, database=DATABASE,
               login=os.getenv("LIQ_LOGIN"),
               password=os.getenv("LIQ_PASSWORD")) as liq_db:
        _location_df = liq_db.execute(sq.contact_query, params=(custid,))

    rmi_xml = build_rmi_xml(_test_data, custid)
    location_xml = build_update_customer_location_xml(custid, _location_df)

    with LiqDB(server=SERVER, database=DATABASE,
               login=os.getenv("LIQ_LOGIN"),
               password=os.getenv("LIQ_PASSWORD")) as liq_db:
        _rmi_df = liq_db.execute(sq.rmi_query, params=(custid,))
    rmi_id = _rmi_df.iloc[:, 0].unique().tolist()
    update_rmi = build_update_conso_customer_xml(custid, _test_data, rmi_id, _location_df)

    print("customer XML length:", len(customer_xml))
    print("rmi XML length:", len(rmi_xml))
    print("location XML length:", len(location_xml))
