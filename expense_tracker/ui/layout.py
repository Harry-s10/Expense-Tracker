import reflex as rx

from expense_tracker.ui.sidebar import sidebar


def base_layout(child: rx.Component) -> rx.Component:
    """
    New Layout Structure:
    [        Navbar (Full Width)       ]
    [ Sidebar (Fixed) ] [ Content Area ]
    """
    return rx.el.div(
        rx.el.div(
            sidebar(),
            rx.el.main(
                child,
                rx.toast.provider(),
                class_name="p-8 flex flex-col w-full min-h-[100vh] overflow-y-auto",
            ),
            class_name="flex flex-row bg-gray-50 min-h-screen w-full",
        )
    )
