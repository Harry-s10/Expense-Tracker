import reflex as rx


def empty_component(condition, msg: str, icon: str, subtitle: str):
    return rx.cond(
        condition,
        rx.center(
            rx.vstack(
                rx.box(
                    rx.icon(icon, size=48, stroke_width=1.5),
                    class_name="p-4 rounded-full bg-slate-100 dark:bg-slate-800 text-slate-400 mb-4",
                ),
                rx.text(msg, class_name="text-lg font-semibold text-slate-900 dark:text-white"),
                rx.text(
                    subtitle,
                    class_name="text-sm text-slate-500 dark:text-slate-400",
                ),
                class_name="text-center",
            ),
            class_name="py-16 border-2 border-dashed border-slate-200 dark:border-slate-700 rounded-xl bg-slate-50/50 dark:bg-slate-900/50",
        ),
    )
