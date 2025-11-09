from typing import List, Optional
from azure.cosmos import (
    CosmosClient,
    PartitionKey,
    exceptions,
    DatabaseProxy,
    ContainerProxy,
)
import os
import dotenv


dotenv.load_dotenv()

CONNECTION_STRING = os.getenv("COSMOSDB_CONNECTION_STRING", "")


def connect_to_cosmosdb() -> CosmosClient:
    client = CosmosClient.from_connection_string(CONNECTION_STRING)
    return client


def select(
    client: CosmosClient,
    database_name: str,
    container_name: str,
    query: str,
    parameters: Optional[List[dict]] = None,
) -> list:
    database = client.get_database_client(database_name)
    container = database.get_container_client(container_name)
    items = list(
        container.query_items(
            query=query, parameters=parameters, enable_cross_partition_query=True
        )
    )
    return items


def create_database(client: CosmosClient, database_name: str):
    try:
        database = client.create_database(id=database_name)
        return database
    except exceptions.CosmosResourceExistsError:
        print(f"Database '{database_name}' já existe.")
        return client.get_database_client(database_name)


def create_container(
    database: DatabaseProxy,
    container_name: str,
    partition_key: PartitionKey,
):
    try:
        container = database.create_container(
            id=container_name, partition_key=partition_key
        )
        return container
    except exceptions.CosmosResourceExistsError:
        print(f"Container '{container_name}' já existe.")
        return database.get_container_client(container_name)


def get_container(
    database: DatabaseProxy,
    container_name: str,
) -> ContainerProxy | None:
    try:
        container = database.get_container_client(container_name)
        return container
    except exceptions.CosmosResourceNotFoundError:
        print(f"Container '{container_name}' não encontrado.")
        return None


def insert_item(container: ContainerProxy, item: dict):
    try:
        container.create_item(body=item)
    except exceptions.CosmosResourceExistsError:
        print(f"Item com id '{item.get('id')}' já existe.")


def get_item_by_id(
    container: ContainerProxy,
    item_id: str,
    partition_key_value: str,
) -> Optional[dict]:
    try:
        item = container.read_item(item=item_id, partition_key=partition_key_value)
        return item
    except exceptions.CosmosResourceNotFoundError:
        print(f"Item com id '{item_id}' não encontrado.")
        return None


def get_all_items(container: ContainerProxy) -> list:
    try:
        items = list(container.read_all_items())
        return items
    except exceptions.CosmosResourceNotFoundError:
        print("Nenhum item encontrado no container.")
        return []


def update_item(container: ContainerProxy, item: dict):
    try:
        container.upsert_item(body=item)
    except exceptions.CosmosResourceNotFoundError:
        print(f"Item com id '{item.get('id')}' não encontrado.")


def delete_item(
    container: ContainerProxy,
    item_id: str,
    partition_key_value: str,
):
    try:
        container.delete_item(item=item_id, partition_key=partition_key_value)
    except exceptions.CosmosResourceNotFoundError:
        print(f"Item com id '{item_id}' não encontrado.")


def main():
    client = connect_to_cosmosdb()
    database_name = "Product"
    database = create_database(client, database_name)
    print(f"Database '{database}'")
    container_name = "Category"
    partition_key = PartitionKey(path="/id")
    container = create_container(database, container_name, partition_key)
    print(f"Container '{container}'")
    item = {
        "id": "2",
        "name": "Games",
        "description": "Jogos e consoles",
        "active": True,
        "data": {
            "created_at": "2024-06-01T12:00:00Z",
            "updated_at": "2024-06-01T12:00:00Z",
        },
    }
    insert_item(container, item)
    print(f"Item inserido: {item}")
    container_name = "ProductID"
    container = get_container(database, container_name)
    if container:
        item_product = get_item_by_id(container, "1", "1")
        if item_product:
            item_product["price"] = 10000.00
            update_item(container, item_product)
        else:
            insert_item(
                container,
                {
                    "id": "1",
                    "name": "PlayStation 5",
                    "description": "Console de última geração da Sony",
                    "price": 4999.99,
                    "category_id": "2",
                    "active": True,
                    "data": {
                        "created_at": "2024-06-01T12:00:00Z",
                        "updated_at": "2024-06-01T12:00:00Z",
                    },
                },
            )
            insert_item(
                container,
                {
                    "id": "2",
                    "name": "Xbox Series X",
                    "description": "Console de última geração da Microsoft",
                    "price": 4999.99,
                    "category_id": "2",
                    "active": True,
                    "data": {
                        "created_at": "2024-06-01T12:00:00Z",
                        "updated_at": "2024-06-01T12:00:00Z",
                    },
                },
            )
        items = get_all_items(container)
        for it in items:
            print(it)


if __name__ == "__main__":
    main()
