base_url = "http://az1-srp-triodos.tesselate.local:8081/api"
auth_url = base_url + "/auth?login={login}&password={pwd}"
create_customer_url = base_url + "/masterdata/customer/create/or/update?destType=back&category=lending"
create_trade_url = "http://az1-srp-triodos.tesselate.local:8081/api/lending/trade/create?destType=back&category=lending"
create_contract_url = "http://az1-srp-triodos.tesselate.local:8081/api/lending/loandeal/create?destType=back&category=lending"

update_url = base_url + "/masterdata/customer/update"

output_folder = r"C:\Users\HocineHami\PycharmProjects\PyScripts\hive_t\outputs\{folder}\{file_name}.xlsx"
headers = {"Content-Type": "application/json", "Accept": "*/*", "Authorization": ""}

SERVER = "10.1.10.7,1434"
DATABASE = "LIQ_TEST"

TEMPLATE_PATH = r"./inputs/{file_name}.xlsx"
