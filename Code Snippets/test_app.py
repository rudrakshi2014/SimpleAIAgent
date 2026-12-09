import asyncio
from fastapi import FastAPI
from pydantic import BaseModel, Field
from fastmcp import FastMCP, Client

# ==========================================
# 1. Local MCP Server #1: Inventory Service
# ==========================================
inventory_mcp = FastMCP("InventoryServer")

STOCK_DB = {"laptop": 14, "keyboard": 42, "mouse": 0}


@inventory_mcp.tool
def check_stock(item: str) -> int:
    """Return available stock count for an item."""
    return STOCK_DB.get(item.lower(), 0)


# ==========================================
# 2. Local MCP Server #2: Pricing Service
# ==========================================
pricing_mcp = FastMCP("PricingServer")

PRICE_DB = {"laptop": 1200.0, "keyboard": 85.0, "mouse": 45.0}


@pricing_mcp.tool
def calculate_quote(item: str, quantity: int) -> float:
    """Calculate total price for an item and quantity."""
    unit_price = PRICE_DB.get(item.lower(), 0.0)
    return round(unit_price * quantity, 2)


# ==========================================
# 3. Pydantic Models
# ==========================================
class OrderRequest(BaseModel):
    item: str = Field(..., examples=["laptop"])
    quantity: int = Field(..., gt=0, examples=[2])


class OrderResponse(BaseModel):
    item: str
    requested_quantity: int
    available_stock: int
    in_stock: bool
    total_price: float


# ==========================================
# 4. FastAPI App + FastMCP Client + Asyncio
# ==========================================
app = FastAPI(title="FastAPI + Multi-MCP Gateway")


@app.post("/order-check", response_model=OrderResponse)
async def check_order(order: OrderRequest):
    # Connect directly to both local FastMCP servers in-memory
    async with (
        Client(inventory_mcp) as inv_client,
        Client(pricing_mcp) as price_client,
    ):
        # Execute both MCP tool calls concurrently via asyncio
        stock_result, price_result = await asyncio.gather(
            inv_client.call_tool("check_stock", {"item": order.item}),
            price_client.call_tool(
                "calculate_quote",
                {"item": order.item, "quantity": order.quantity},
            ),
        )

    available = int(stock_result.data)
    total = float(price_result.data)

    return OrderResponse(
        item=order.item,
        requested_quantity=order.quantity,
        available_stock=available,
        in_stock=available >= order.quantity,
        total_price=total,
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)