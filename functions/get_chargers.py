from boto3.dynamodb.conditions import Key

from functions.db import table
from functions.responses import json_response
from functions.towns import normalize_town


def handler(event, context):
    # queryStringParameters is None when the address has no parameters.
    params = event.get("queryStringParameters") or {}
    town = normalize_town(params.get("town"))
    if not town:
        return json_response(400, {"error": "Parametar town je obavezan."})

    # Query on the index reads only this town's items, not the whole table.
    query = {"IndexName": "TownIndex", "KeyConditionExpression": Key("town").eq(town)}
    chargers = []
    while True:
        page = table.query(**query)
        chargers.extend(page["Items"])
        # One query returns at most 1 MB, the rest comes in further pages.
        if "LastEvaluatedKey" not in page:
            break
        query["ExclusiveStartKey"] = page["LastEvaluatedKey"]

    return json_response(200, {"town": town, "count": len(chargers), "chargers": chargers})
