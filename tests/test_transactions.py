import pytest
from httpx import AsyncClient
from unittest.mock import patch, AsyncMock
from datetime import date
from decimal import Decimal

from tests.conftest import MOCK_USER_ID
from schemas.transaction import TransactionResponse, TransactionListResponse
from core.exceptions import NotFoundError


class TestTransactionsEndpoints:
    """Test cases for transactions endpoints."""

    # GET /transactions tests
    @pytest.mark.asyncio
    async def test_get_transactions_returns_200(self, client: AsyncClient, sample_transaction):
        """Test that GET /transactions returns 200."""
        mock_response = TransactionListResponse(
            transactions=[TransactionResponse(**sample_transaction)],
            total=1,
            page=1,
            page_size=20,
            total_pages=1
        )
        
        with patch("api.transactions.transaction_service.get_transactions", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            response = await client.get("/api/v1/transactions")
            
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_transactions_returns_paginated_list(self, client: AsyncClient, sample_transaction):
        """Test that GET /transactions returns paginated list."""
        mock_response = TransactionListResponse(
            transactions=[TransactionResponse(**sample_transaction)],
            total=1,
            page=1,
            page_size=20,
            total_pages=1
        )
        
        with patch("api.transactions.transaction_service.get_transactions", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            response = await client.get("/api/v1/transactions")
            data = response.json()
            
            assert "transactions" in data
            assert "total" in data
            assert "page" in data
            assert "page_size" in data
            assert "total_pages" in data

    @pytest.mark.asyncio
    async def test_get_transactions_with_pagination(self, client: AsyncClient, sample_transaction):
        """Test pagination parameters."""
        mock_response = TransactionListResponse(
            transactions=[TransactionResponse(**sample_transaction)],
            total=50,
            page=2,
            page_size=10,
            total_pages=5
        )
        
        with patch("api.transactions.transaction_service.get_transactions", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            response = await client.get("/api/v1/transactions?page=2&page_size=10")
            
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_transactions_filter_by_type(self, client: AsyncClient, sample_transaction):
        """Test filtering transactions by type."""
        mock_response = TransactionListResponse(
            transactions=[TransactionResponse(**sample_transaction)],
            total=1,
            page=1,
            page_size=20,
            total_pages=1
        )
        
        with patch("api.transactions.transaction_service.get_transactions", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            response = await client.get("/api/v1/transactions?type=expense")
            
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_transactions_filter_by_date_range(self, client: AsyncClient, sample_transaction):
        """Test filtering transactions by date range."""
        mock_response = TransactionListResponse(
            transactions=[TransactionResponse(**sample_transaction)],
            total=1,
            page=1,
            page_size=20,
            total_pages=1
        )
        
        with patch("api.transactions.transaction_service.get_transactions", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            response = await client.get(
                "/api/v1/transactions?start_date=2024-01-01&end_date=2024-01-31"
            )
            
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_transactions_filter_by_amount_range(self, client: AsyncClient, sample_transaction):
        """Test filtering transactions by amount range."""
        mock_response = TransactionListResponse(
            transactions=[TransactionResponse(**sample_transaction)],
            total=1,
            page=1,
            page_size=20,
            total_pages=1
        )
        
        with patch("api.transactions.transaction_service.get_transactions", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response
            
            response = await client.get(
                "/api/v1/transactions?min_amount=10&max_amount=100"
            )
            
            assert response.status_code == 200

    # GET /transactions/{id} tests
    @pytest.mark.asyncio
    async def test_get_single_transaction_returns_200(self, client: AsyncClient, sample_transaction):
        """Test that GET /transactions/{id} returns 200."""
        mock_transaction = TransactionResponse(**sample_transaction)
        
        with patch("api.transactions.transaction_service.get_transaction", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_transaction
            
            response = await client.get("/api/v1/transactions/txn-123")
            
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_single_transaction_not_found(self, client: AsyncClient):
        """Test that GET /transactions/{id} returns 404 for non-existent transaction."""
        with patch("api.transactions.transaction_service.get_transaction", new_callable=AsyncMock) as mock_get:
            mock_get.side_effect = NotFoundError("Transaction")
            
            response = await client.get("/api/v1/transactions/nonexistent")
            
            assert response.status_code == 404

    # POST /transactions tests
    @pytest.mark.asyncio
    async def test_create_transaction_returns_201(self, client: AsyncClient, sample_transaction):
        """Test that POST /transactions returns 201."""
        mock_transaction = TransactionResponse(**sample_transaction)
        
        with patch("api.transactions.transaction_service.create_transaction", new_callable=AsyncMock) as mock_create:
            mock_create.return_value = mock_transaction
            
            response = await client.post(
                "/api/v1/transactions",
                json={
                    "amount": 25.50,
                    "description": "Lunch",
                    "category_id": "cat-123",
                    "transaction_date": "2024-01-15",
                    "type": "expense"
                }
            )
            
            assert response.status_code == 201

    @pytest.mark.asyncio
    async def test_create_transaction_with_notes(self, client: AsyncClient, sample_transaction):
        """Test creating transaction with notes."""
        mock_transaction = TransactionResponse(**sample_transaction)
        
        with patch("api.transactions.transaction_service.create_transaction", new_callable=AsyncMock) as mock_create:
            mock_create.return_value = mock_transaction
            
            response = await client.post(
                "/api/v1/transactions",
                json={
                    "amount": 25.50,
                    "description": "Lunch",
                    "category_id": "cat-123",
                    "transaction_date": "2024-01-15",
                    "type": "expense",
                    "notes": "Team lunch"
                }
            )
            
            assert response.status_code == 201

    @pytest.mark.asyncio
    async def test_create_transaction_missing_amount(self, client: AsyncClient):
        """Test that POST /transactions fails without amount."""
        response = await client.post(
            "/api/v1/transactions",
            json={
                "description": "Test",
                "category_id": "cat-123",
                "transaction_date": "2024-01-15",
                "type": "expense"
            }
        )
        
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_create_transaction_invalid_type(self, client: AsyncClient):
        """Test that POST /transactions fails with invalid type."""
        response = await client.post(
            "/api/v1/transactions",
            json={
                "amount": 25.50,
                "description": "Test",
                "category_id": "cat-123",
                "transaction_date": "2024-01-15",
                "type": "invalid"
            }
        )
        
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_create_transaction_negative_amount(self, client: AsyncClient):
        """Test that POST /transactions fails with negative amount."""
        response = await client.post(
            "/api/v1/transactions",
            json={
                "amount": -25.50,
                "description": "Test",
                "category_id": "cat-123",
                "transaction_date": "2024-01-15",
                "type": "expense"
            }
        )
        
        assert response.status_code == 422

    # PATCH /transactions/{id} tests
    @pytest.mark.asyncio
    async def test_update_transaction_returns_200(self, client: AsyncClient, sample_transaction):
        """Test that PATCH /transactions/{id} returns 200."""
        updated_transaction = sample_transaction.copy()
        updated_transaction["amount"] = 30.00
        mock_transaction = TransactionResponse(**updated_transaction)
        
        with patch("api.transactions.transaction_service.update_transaction", new_callable=AsyncMock) as mock_update:
            mock_update.return_value = mock_transaction
            
            response = await client.patch(
                "/api/v1/transactions/txn-123",
                json={"amount": 30.00}
            )
            
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_update_transaction_not_found(self, client: AsyncClient):
        """Test that PATCH /transactions/{id} returns 404 for non-existent transaction."""
        with patch("api.transactions.transaction_service.update_transaction", new_callable=AsyncMock) as mock_update:
            mock_update.side_effect = NotFoundError("Transaction")
            
            response = await client.patch(
                "/api/v1/transactions/nonexistent",
                json={"amount": 30.00}
            )
            
            assert response.status_code == 404

    # DELETE /transactions/{id} tests
    @pytest.mark.asyncio
    async def test_delete_transaction_returns_204(self, client: AsyncClient):
        """Test that DELETE /transactions/{id} returns 204."""
        with patch("api.transactions.transaction_service.delete_transaction", new_callable=AsyncMock) as mock_delete:
            mock_delete.return_value = None
            
            response = await client.delete("/api/v1/transactions/txn-123")
            
            assert response.status_code == 204

    @pytest.mark.asyncio
    async def test_delete_transaction_not_found(self, client: AsyncClient):
        """Test that DELETE /transactions/{id} returns 404 for non-existent transaction."""
        with patch("api.transactions.transaction_service.delete_transaction", new_callable=AsyncMock) as mock_delete:
            mock_delete.side_effect = NotFoundError("Transaction")
            
            response = await client.delete("/api/v1/transactions/nonexistent")
            
            assert response.status_code == 404
