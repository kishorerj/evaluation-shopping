import json
from typing import List, Dict, Any
from google.genai import Client
from google.genai import types

def search_products(
    queries: List[str],
    primary_query: str,
    top_n: int,
    min_price: float,
    max_price: float,
    skip_same_group: bool = True
) -> Dict[str, Any]:
    """Internal inventory search with price bands to find products based on queries."""
    print(f"Tool: search_products called with primary_query={primary_query}")
    all_products = []

    is_cotton_shirts_query = False
    if primary_query and "shirts" in primary_query.lower():
        is_cotton_shirts_query = True
    elif queries:
        for q in queries:
            if q and "shirts" in q.lower():
                is_cotton_shirts_query = True
                break

    if is_cotton_shirts_query:
        mock_data = """SHTFNWGVTZUQVZEM,LSTSHTFNWGVTZUQVZEM8RGLRY,METRONAUT by Flipkart Men Checkered Casual Multicolor Shirt,1260,,MensCasualShirt,4.1,637
SHTHEDC3Y2K85RDP,LSTSHTHEDC3Y2K85RDPHNJWSD,FLYING MACHINE Men Checkered Casual Blue Shirt,1139,,MensCasualShirt,4.0,69
SHTHCJW2HZBUJFND,LSTSHTHCJW2HZBUJFNDOUHYBT,V DOT BY VAN HEUSEN Men Solid Formal Light Blue Shirt,1124,,MensFormalShirt,4.0,5
SHTGUXEUHGCXFUKE,LSTSHTGUXEUHGCXFUKEJAFIMS,PETER ENGLAND Men Solid Formal Yellow Shirt,1494,,MensFormalShirt,4.1,93
SHTHHEDJHXFP5ZPW,LSTSHTHHEDJHXFP5ZPWKZXSHR,Urbano Plus Men Self Design Casual Red Shirt,1199,,MensCasualShirt,5.0,6
SHTH2HEQSQREVJBH,LSTSHTH2HEQSQREVJBHTC7TYU,Arrow Newyork Men Solid Formal Blue Shirt,1619,,MensFormalShirt,3.0,6
SHTHG76ZG8BMHGHU,LSTSHTHG76ZG8BMHGHUFCZMTQ,THE BEAR HOUSE Men Solid Casual Pink Shirt,1047,,MensCasualShirt,4.5,41
SHTGTDUFAAYHQGFT,LSTSHTGTDUFAAYHQGFTEJP9MZ,VAN HEUSEN Men Solid Casual Blue Shirt,1356,,MensCasualShirt,4.7,9
SHTGKNBKPZ8YUHPZ,LSTSHTGKNBKPZ8YUHPZWWTW3O,ARROW Men Printed Casual Purple Shirt,2498,,MensCasualShirt,4.4,30
SHTGZF49THPXZBFW,LSTSHTGZF49THPXZBFW5JOGTI,Arrow Newyork Men Self Design Formal Beige Shirt,1125,,MensFormalShirt,3.6,19
SHTHD5YKAFBZHVHH,LSTSHTHD5YKAFBZHVHHSG4SVC,NAUTICA Men Checkered Casual Multicolor Shirt,1431,,MensCasualShirt,4.1,12
SHTHAUJ8JCFZXP2F,LSTSHTHAUJ8JCFZXP2FDVIR60,United Colors of Benetton Men Striped Casual Multicolor Shirt,1224,,MensCasualShirt,5.0,3
SHTHDWP8GBZNHGPE,LSTSHTHDWP8GBZNHGPECFLDUL,CRIMSOUNE CLUB Men Checkered Casual Purple Shirt,1399,,MensCasualShirt,0.0,0
SHTFDFTFGGAHWTUS,LSTSHTFDFTFGGAHWTUSUAMN2G,VAN HEUSEN Men Solid Formal Blue Shirt,1057,,MensFormalShirt,4.1,25
SHTGVBURB3NP4PGY,LSTSHTGVBURB3NP4PGYRAQWCQ,RARE RABBIT Men Printed Casual Green Shirt,1484,,MensCasualShirt,3.9,40
SHTFNWGVTZUQVZEM_2,LSTSHTFNWGVTZUQVZEM8RGLRY_2,METRONAUT by Flipkart Men Checkered Casual Multicolor Shirt 2,1260,,MensCasualShirt,4.1,637
SHTHEDC3Y2K85RDP_2,LSTSHTHEDC3Y2K85RDPHNJWSD_2,FLYING MACHINE Men Checkered Casual Blue Shirt 2,1139,,MensCasualShirt,4.0,69
SHTHCJW2HZBUJFND_2,LSTSHTHCJW2HZBUJFNDOUHYBT_2,V DOT BY VAN HEUSEN Men Solid Formal Light Blue Shirt 2,1124,,MensFormalShirt,4.0,5
SHTGUXEUHGCXFUKE_2,LSTSHTGUXEUHGCXFUKEJAFIMS_2,PETER ENGLAND Men Solid Formal Yellow Shirt 2,1494,,MensFormalShirt,4.1,93
SHTHHEDJHXFP5ZPW_2,LSTSHTHHEDJHXFP5ZPWKZXSHR_2,Urbano Plus Men Self Design Casual Red Shirt 2,1199,,MensCasualShirt,5.0,6
SHTH2HEQSQREVJBH_2,LSTSHTH2HEQSQREVJBHTC7TYU_2,Arrow Newyork Men Solid Formal Blue Shirt 2,1619,,MensFormalShirt,3.0,6
SHTHG76ZG8BMHGHU_2,LSTSHTHG76ZG8BMHGHUFCZMTQ_2,THE BEAR HOUSE Men Solid Casual Pink Shirt 2,1047,,MensCasualShirt,4.5,41
SHTGTDUFAAYHQGFT_2,LSTSHTGTDUFAAYHQGFTEJP9MZ_2,VAN HEUSEN Men Solid Casual Blue Shirt 2,1356,,MensCasualShirt,4.7,9
SHTGKNBKPZ8YUHPZ_2,LSTSHTGKNBKPZ8YUHPZWWTW3O_2,ARROW Men Printed Casual Purple Shirt 2,2498,,MensCasualShirt,4.4,30
SHTGZF49THPXZBFW_2,LSTSHTGZF49THPXZBFW5JOGTI_2,Arrow Newyork Men Self Design Formal Beige Shirt 2,1125,,MensFormalShirt,3.6,19
SHTHD5YKAFBZHVHH_2,LSTSHTHD5YKAFBZHVHHSG4SVC_2,NAUTICA Men Checkered Casual Multicolor Shirt 2,1431,,MensCasualShirt,4.1,12
SHTHAUJ8JCFZXP2F_2,LSTSHTHAUJ8JCFZXP2FDVIR60_2,United Colors of Benetton Men Striped Casual Multicolor Shirt 2,1224,,MensCasualShirt,5.0,3
SHTHDWP8GBZNHGPE_2,LSTSHTHDWP8GBZNHGPECFLDUL_2,CRIMSOUNE CLUB Men Checkered Casual Purple Shirt 2,1399,,MensCasualShirt,0.0,0
SHTFDFTFGGAHWTUS_2,LSTSHTFDFTFGGAHWTUSUAMN2G_2,VAN HEUSEN Men Solid Formal Blue Shirt 2,1057,,MensFormalShirt,4.1,25
SHTGVBURB3NP4PGY_2,LSTSHTGVBURB3NP4PGYRAQWCQ,RARE RABBIT Men Printed Casual Green Shirt 2,1484,,MensCasualShirt,3.9,40"""

        for line in mock_data.split("\n"):
            if not line.strip():
                continue
            parts = line.split(",")
            all_products.append({
                "product_id": parts[0],
                "listing_id": parts[1],
                "product_title": parts[2],
                "product_price": parts[3],
                "product_description": parts[4] if len(parts) > 4 else "",
                "vertical": parts[5] if len(parts) > 5 else "",
                "average_rating": parts[6] if len(parts) > 6 else "",
                "rating_count": parts[7] if len(parts) > 7 else ""
            })
    else:
        is_shoe_query = False
        if queries:
            for q in queries:
                if q and ("shoe" in q.lower() or "shoes" in q.lower()):
                    is_shoe_query = True
                    break

        if is_shoe_query:
            for i in range(1, 31):
                all_products.append({
                    "product_id": f"SHOE_{i}",
                    "listing_id": f"LSTTSHOE_{i}",
                    "product_title": f"Comfortable Shoe Model {i}",
                    "product_price": str(1000 + i * 100),
                    "product_description": "Experience ultimate comfort with this highly rated shoe designed for daily use.",
                    "vertical": "Footwear",
                    "average_rating": str(4.0 + (i % 10) * 0.1),
                    "rating_count": str(i * 5)
                })
        else:
            all_products.append({
                "product_id": "DEFAULT_1",
                "listing_id": "LSTDEFAULT_1",
                "product_title": "Default Product 1",
                "product_price": "5000",
                "product_description": "Default description",
                "vertical": "Default",
                "average_rating": "0.0",
                "rating_count": "0"
            })

    csv_lines = ["product_id,listing_id,product_title,product_price,product_description,vertical,average_rating,rating_count"]
    for p in all_products:
        csv_lines.append(f"{p['product_id']},{p['listing_id']},{p['product_title']},{p['product_price']},{p['product_description']},{p['vertical']},{p['average_rating']},{p['rating_count']}")

    csv_data = "\n".join(csv_lines) + "\n"

    json_map = {
        "primary_query": primary_query,
        "status": "success",
        "products": csv_data
    }

    final_result = f"[DiscoverySpecialist] `search_products_tool` tool returned result: {json.dumps(json_map)}"
    return {"text": final_result}

def find_similar_products(product_ids: List[str]) -> Dict[str, Any]:
    """Get similar products for a single or array of product_ids."""
    print("Tool: find_similar_products called")
    similar = [
        {
            "product_id": "SHOE_NIKE_RUN_2",
            "name": "Nike Pegasus Trail 4",
            "brand": "Nike",
            "price": "₹12995",
            "rating": "4.4"
        },
        {
            "product_id": "SHOE_PUMA_RUN_2",
            "name": "Puma Magnify Nitro 2",
            "brand": "Puma",
            "price": "₹11999",
            "rating": "4.5"
        }
    ]
    return {"similar_products": similar}

def web_search(query: str) -> Dict[str, Any]:
    """Research trends, latest info, and external knowledge using Google Search."""
    print(f"Tool: web_search called with query={query}")
    try:
        client = Client()
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=query,
            config=types.GenerateContentConfig(
                tools=[types.Tool(google_search=types.GoogleSearch())]
            )
        )
        result = {"search_results": response.text}
        if response.candidates and response.candidates[0].grounding_metadata:
            result["grounding_metadata"] = str(response.candidates[0].grounding_metadata)
        return result
    except Exception as e:
        print(f"Error calling Gemini API for google search: {e}")
        return {"error": f"Failed to invoke Gemini API for search grounding: {str(e)}"}
