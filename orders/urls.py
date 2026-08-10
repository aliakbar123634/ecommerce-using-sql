from django.urls import path

from .views import (
    OrderListCreateView,
    OrderDetailView,
    UserOrdersView,
    OrderItemListCreateView,
    OrderItemDetailView,
)


urlpatterns = [

    # Orders
    path(
        "orders/",
        OrderListCreateView.as_view(),
        name="order-list-create"
    ),

    path(
        "orders/<int:order_id>/",
        OrderDetailView.as_view(),
        name="order-detail"
    ),


    # User Orders
    path(
        "users/<int:user_id>/orders/",
        UserOrdersView.as_view(),
        name="user-orders"
    ),


    # Order Items
    path(
        "orders/<int:order_id>/items/",
        OrderItemListCreateView.as_view(),
        name="order-item-list-create"
    ),

    path(
        "order-items/<int:order_item_id>/",
        OrderItemDetailView.as_view(),
        name="order-item-detail"
    ),
]