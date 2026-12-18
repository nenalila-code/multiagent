
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END
from typing import TypedDict
import requests


api_key = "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"

llm = ChatOpenAI(model="gpt-4o", api_key=api_key)


# State
class State(TypedDict):
    topic: str
    search_query: str
    products: list
    analysis: str
    recommendation: str


# Common LLM function
def llm_call(role, prompt):
    response = llm.invoke([
        ("system", role),
        ("user", prompt)
    ])
    return response.content


def agent1(s):

    query = llm_call(
        "You are a clothing search expert. "
        "Convert user requests into short clothing search keywords.",
        f"Understand this clothing request: {s['topic']}. "
        "Return only search keywords."
    )

    print("Agent 1 - Query:", query)

    return {"search_query": query.strip()}


def agent2(s):

    response = requests.get(
        "https://dummyjson.com/products/search",
        params={"q": s["search_query"], "limit": 20}
    )

    data = response.json()

    clothes = []

    for product in data["products"]:
        if product["category"] in [
            "mens-shirts",
            "womens-dresses",
            "tops",
            "womens-shoes"
        ]:
            clothes.append(product)

    print("Agent 2 - Products Found:", len(clothes))

    return {"products": clothes}


def agent3(s):

    if len(s["products"]) == 0:
        analysis = "No matching clothes found."

    else:
        product_data = ""

        for p in s["products"]:
            product_data += (
                f"\nName: {p['title']}"
                f"\nPrice: ${p['price']}"
                f"\nRating: {p['rating']}\n"
            )

        analysis = llm_call(
            "You are a product analyzer. Compare products "
            "based on price and rating. Identify the best options.",
            f"Analyze these clothing products:\n{product_data}"
        )

    print("Agent 3 - Analysis:", analysis)

    return {"analysis": analysis}

def agent4(s):

    recommendation = llm_call(
        "You are a professional clothing shopping assistant.",
        f"""
        User wants: {s['topic']}

        Product analysis:
        {s['analysis']}

        Give a clear and helpful final recommendation.
        If no products are found, inform the user.
        """
    )

    print("\nAgent 4 - Final Recommendation:")
    print(recommendation)

    return {"recommendation": recommendation}


# Create Graph
graph_clothes = StateGraph(State)

# Add Nodes
graph_clothes.add_node("agent1", agent1)
graph_clothes.add_node("agent2", agent2)
graph_clothes.add_node("agent3", agent3)
graph_clothes.add_node("agent4", agent4)

# Add Edges
graph_clothes.add_edge(START, "agent1")
graph_clothes.add_edge("agent1", "agent2")
graph_clothes.add_edge("agent2", "agent3")
graph_clothes.add_edge("agent3", "agent4")
graph_clothes.add_edge("agent4", END)

# Compile Graph
app = graph_clothes.compile()

# User Input
result = app.invoke({
    "topic": input("Enter clothes name: "),
    "search_query": "",
    "products": [],
    "analysis": "",
    "recommendation": ""
})

print("\nFinal Output:")
print(result["recommendation"])
