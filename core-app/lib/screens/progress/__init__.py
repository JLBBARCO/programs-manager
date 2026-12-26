# External Libraries
from threading import Thread
from typing import Any
from time import sleep

# Internal Libraries
import customtkinter as ctk
from lib.log import info, error as log_error
from lib.execution import ExecutionCancelled, is_cancelled
from lib.i18n import t

class ProgressScreen(ctk.CTkFrame):
    def __init__(self, master: Any, options_array):
        super().__init__(master)
        self.pack(fill="both", expand=True)
        
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.pack(padx=10, pady=10, fill='both', expand=True)

        self.progress_bar = ctk.CTkProgressBar(self.main_frame, height=20, mode='indeterminate')
        self.progress_bar.pack(padx=10, pady=10, side='top', fill='x')

        self.progress_label = ctk.CTkLabel(self.main_frame, text=t('progress.percentage', percentage=0))
        self.progress_label.pack(padx=10, pady=10, side='top', fill='x')

        self.progress_info_label = ctk.CTkLabel(self.main_frame, text=t('progress.info', message=t('progress.waiting')))
        self.progress_info_label.pack(padx=10, pady=10, side='top', fill='x')

        self.message_label = ctk.CTkLabel(self.main_frame)
        self.main_frame.bind('<Configure>', self._on_main_frame_resize, add='+')
        self._close_countdown = None
        self._close_scheduled = False

        self.progress_bar.set(0)
        self.progress_bar.start()
        self.after(0, lambda: self.pipeline_executions(options_array))

    def _on_main_frame_resize(self, event):
        wraplength = max(1, event.width - 40)
        for label in (self.progress_label, self.progress_info_label, self.message_label):
            label.configure(wraplength=wraplength)

    def pipeline_executions(self, options_array):
        if not options_array:
            self._update_progress(1, t('status.no_options_selected'))
            return

        Thread(target=self._run_pipeline, args=(list(options_array),), daemon=True).start()

    def _run_pipeline(self, options_array):
        total = len(options_array)
        for index, option in enumerate(options_array, start=1):
            if is_cancelled():
                return
            option_type = option.get('type', '')
            option_name = option.get('name', option.get('id', 'Unknown option'))
            self._update_progress((index - 1) / total, t('progress.executing', name=option_name))

            try:
                if option_type == 'uninstall':
                    from lib.uninstall import uninstall
                    uninstall([option])
                elif option_type == 'install':
                    from lib.install import install
                    install([option])
                elif option_type == 'function':
                    from lib.functions import functions
                    functions(option)
                else:
                    raise ValueError(f'Unsupported option type: {option_type}')
            except ExecutionCancelled:
                return
            except Exception as exception:
                self._update_progress((index - 1) / total, t('progress.error', name=option_name, error=exception))
                continue

            self._update_progress(index / total, t('progress.completed', name=option_name))

            sleep(0.1)  # Simulate some processing time

        if not is_cancelled():
            self._update_progress(1, t('progress.pipeline_completed'))

    def _update_progress(self, value, message):
        try:
            self.after(0, self._apply_progress, value, message)
        except Exception as e:
            log_error(e)
            return

    def _apply_progress(self, value, message):
        percentage = int(value * 100)
        self.progress_label.configure(text=t('progress.percentage', percentage=percentage))
        self.progress_info_label.configure(text=t('progress.info', message=message))

        if value >= 1 and not self._close_scheduled:
            self.progress_bar.stop()
            self.progress_bar.configure(mode='determinate')
            self.progress_bar.set(1)
            self._close_scheduled = True
            info("Pipeline completed successfully.")
            self.after(0, self.close_program)


    def close_program(self):
        if self._close_countdown is not None:
            return

        self.message_label.pack(padx=10, pady=10, side='top')
        self._close_countdown = 60
        self._update_close_message()

    def _update_close_message(self):
        if self._close_countdown is None:
            return

        if self._close_countdown == 0:
            self.message_label.configure(text=t('progress.closing'))
            self.after(250, self.winfo_toplevel().destroy)
            return

        self.message_label.configure(
            text=t('progress.close_countdown', seconds=self._close_countdown)
        )
        self._close_countdown -= 1
        self.after(1000, self._update_close_message)
