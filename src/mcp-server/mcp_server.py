import os
import grpc
from google.adk.agents import Agent
from google.adk.tools import FunctionTool
from flask import Flask, request

import demo_pb2
import demo_pb2_grpc

# Create a gRPC channel to the recommendationservice
RECOMMENDATION_SERVICE_ADDR = os.environ.get("RECOMMENDATION_SERVICE_ADDR", "localhost:8080")
channel = grpc.insecure_channel(RECOMMENDATION_SERVICE_ADDR)
recommendation_stub = demo_pb2_grpc.RecommendationServiceStub(channel)

def get_recommendations(product_ids: list[str]) -> list[str]:
    """Gets product recommendations based on a list of product IDs."""
    request = demo_pb2.ListRecommendationsRequest(product_ids=product_ids)
    response = recommendation_stub.ListRecommendations(request)
    return list(response.product_ids)

recommendation_tool = FunctionTool(
    fn=get_recommendations,
    name="get_recommendations",
    description="Gets product recommendations based on a list of product IDs.",
)

agent = Agent(
    tools=[recommendation_tool],
)

app = Flask(__name__)

@app.route("/chat", methods=["POST"])
def chat():
    message = request.json["message"]
    response = agent.send(message)
    return {"message": response.text}

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=8080)
