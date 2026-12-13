"""한국 외교부 여행경보 응답 파서 테스트."""
import json

import pytest

from worker.collector.travel_advisory import _KoreaApiError, _parse_kr_response

ITEM = {
    "alarm_lvl": 3,
    "country_eng_nm": "Ghana",
    "country_nm": "가나",
    "country_iso_alp2": "GH",
    "written_dt": "2020-10-20",
}


def test_response_body_items_item_list():
    text = json.dumps({
        "response": {
            "header": {"resultCode": "00", "resultMsg": "NORMAL SERVICE."},
            "body": {"items": {"item": [ITEM, ITEM]}, "totalCount": 2},
        }
    })
    items, total = _parse_kr_response(text)
    assert len(items) == 2 and items[0]["country_iso_alp2"] == "GH"
    assert total == 2


def test_response_single_item_dict():
    text = json.dumps({"response": {"header": {"resultCode": "00"},
                                    "body": {"items": {"item": ITEM}, "totalCount": 1}}})
    items, total = _parse_kr_response(text)
    assert items == [ITEM] and total == 1


def test_odcloud_style_data_list():
    text = json.dumps({"currentCount": 1, "data": [ITEM], "totalCount": 1268,
                       "resultCode": 0, "resultMsg": "정상"})
    items, total = _parse_kr_response(text)
    assert items == [ITEM] and total == 1268


def test_empty_items():
    text = json.dumps({"response": {"header": {"resultCode": "00"},
                                    "body": {"items": "", "totalCount": 0}}})
    assert _parse_kr_response(text) == ([], 0)


def test_auth_error_xml():
    text = ("<OpenAPI_ServiceResponse><cmmMsgHeader><returnAuthMsg>"
            "SERVICE_KEY_IS_NOT_REGISTERED_ERROR</returnAuthMsg></cmmMsgHeader>"
            "</OpenAPI_ServiceResponse>")
    with pytest.raises(_KoreaApiError, match="NOT_REGISTERED"):
        _parse_kr_response(text)


def test_error_result_code():
    text = json.dumps({"response": {"header": {"resultCode": "30", "resultMsg": "KEY ERROR"}}})
    with pytest.raises(_KoreaApiError, match="30"):
        _parse_kr_response(text)
