import shutil
import pandas as pd
from typing import Any, Tuple, List
from .const import output_folder
from .const import TEMPLATE_PATH
from dotenv import load_dotenv

load_dotenv()


def get_payloads() -> Tuple[List[dict[str, Any]], pd.DataFrame, List[str]]:
    """Return the use cases (payloads) created and to be sent to the API for testing
    :return:
    """

    template_path = TEMPLATE_PATH.format(file_name="reconciliation_template")
    payload_data: pd.DataFrame = pd.read_excel(template_path, engine="openpyxl", sheet_name="Reconciliation")
    payloads: List[dict[str, Any]] = payload_data.iloc[1:, 3].to_list()
    payloads_type: List[str] = payload_data.iloc[1:, 1].to_list()
    return payloads, payload_data, payloads_type


def save_results(scope: str, data: pd.DataFrame, query_results: pd.DataFrame | None) -> None:
    """Save the test results to excel

    :param scope:
    :param data:
    :param query_results:
    :return:
    """

    final_folder = output_folder.format(folder=scope, file_name="reconciliation_testing_results")
    template_path = TEMPLATE_PATH.format(file_name="reconciliation_template")

    match scope.lower():
        case 'contract':
            sheet_name = "Contract Data"
        case 'lendershare':
            sheet_name = "LenderShare Data"
            pass
        case 'customer':
            sheet_name = "Customer Data"
        case 'deal':
            sheet_name = "Deal Data"
        case _:
            raise ValueError(f"Unknown scope type: {scope}")

    shutil.copy(template_path, final_folder)

    with pd.ExcelWriter(final_folder, engine="openpyxl", mode="a", if_sheet_exists="overlay") as writer:
        data = data.iloc[1:, :]
        data.to_excel(writer, sheet_name="Reconciliation", index=False, startrow=2, header=False)
        if query_results is not None and not query_results.empty:
            query_results.to_excel(writer, sheet_name=sheet_name, index=False, startrow=1, header=True)
