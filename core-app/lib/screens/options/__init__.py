import re
import shutil
import subprocess
import tkinter as tk
from concurrent.futures import ThreadPoolExecutor
from typing import Any
import customtkinter as ctk
from lib.system import name
from lib.log import info, warning, error
from lib.functions.notifications import error_notification
from lib.json import read_system_json
from lib.execution import run
from lib.screens import progress
from lib.i18n import t


install_json_files = (
    {'file': 'cloud-storage', 'system': ['Windows'], 'name': 'Online Storages', 'area': 'online_storages_area'},
    {'file': 'social', 'system': ['Windows', 'Linux'], 'name': 'Social', 'area': 'social_medias_area'},
    {'file': 'development', 'system': ['Windows', 'Linux'], 'name': 'Development', 'area': 'development_area'},
    {'file': 'games', 'system': ['Windows', 'Linux'], 'name': 'Gamer Tools', 'area': 'games_area'},
    {'file': 'internet', 'system': ['Windows', 'Linux'], 'name': 'Internet', 'area': 'internet_area'},
    {'file': 'media', 'system': ['Windows', 'Linux'], 'name': 'Media', 'area': 'media_area'},
    {'file': 'productivity', 'system': ['Windows', 'Linux'], 'name': 'Productivity', 'area': 'productivity_area'},
    {'file': 'security', 'system': ['Windows'], 'name': 'Security', 'area': 'security_area'},
    {'file': 'server', 'system': ['Linux'], 'name': 'Server', 'area': 'server_area'},
    {'file': 'system-tools', 'system': ['Windows', 'Linux'], 'name': 'System Tools', 'area': 'system_tools_area'},
    )
functions_json_files = (
    {'file': 'functions', 'system': ['Windows', 'Linux'], 'name': 'Functions', 'subfolder': 'config'},
)


class OptionsScreen(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.pack(fill="both", expand=True)

        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.pack(padx=10, pady=10, fill='both', expand=True)

        self.options_frame = ctk.CTkFrame(self.main_frame, fg_color='transparent')
        self.options_frame.pack(padx=10, pady=10, side='top', fill='x')
        for column in range(3):
            self.options_frame.grid_columnconfigure(column, weight=1)

        self.install_option = ctk.CTkButton(self.options_frame, text=t('options.install'), command=self.show_install_options)
        self.install_option.grid(row=0, column=0, padx=5, pady=5, sticky='ew')

        self.uninstall_option = ctk.CTkButton(self.options_frame, text=t('options.uninstall'), command=self.show_uninstall_options)
        self.uninstall_option.grid(row=0, column=1, padx=5, pady=5, sticky='ew')

        self.function_options = ctk.CTkButton(self.options_frame, text=t('options.functions'), command=self.show_function_options)
        self.function_options.grid(row=0, column=2, padx=5, pady=5, sticky='ew')
        self.update_options_button('install_option')

        self.data_frame = ctk.CTkScrollableFrame(self.main_frame, width=800, height=400)
        self.data_frame.pack(padx=10, pady=10, fill='both', expand=True)
        self.data_frame.grid_rowconfigure(0, weight=1)

        self.ai_area = ctk.CTkFrame(self.data_frame)

        self.ai_area_title = ctk.CTkLabel(self.ai_area, text=t('category.ai_tools'))
        self.ai_area_title.pack(padx=10, pady=10, anchor='center', side='top')

        self.browser_area = ctk.CTkFrame(self.data_frame)

        self.browser_area_title = ctk.CTkLabel(self.browser_area, text=t('category.browsers'))
        self.browser_area_title.pack(padx=10, pady=10, anchor='center', side='top')

        self.developer_area = ctk.CTkFrame(self.data_frame)

        self.developer_area_title = ctk.CTkLabel(self.developer_area, text=t('category.developer_tools'))
        self.developer_area_title.pack(padx=10, pady=10, anchor='center', side='top')

        self.documents_area = ctk.CTkFrame(self.data_frame)

        self.documents_area_title = ctk.CTkLabel(self.documents_area, text=t('category.documents'))
        self.documents_area_title.pack(padx=10, pady=10, anchor='center', side='top')

        self.development_area = ctk.CTkFrame(self.data_frame)

        self.development_area_title = ctk.CTkLabel(self.development_area, text=t('category.development'))
        self.development_area_title.pack(padx=10, pady=10, anchor='center', side='top')

        self.file_sharing_area = ctk.CTkFrame(self.data_frame)

        self.file_sharing_area_title = ctk.CTkLabel(self.file_sharing_area, text=t('category.file_sharing'))
        self.file_sharing_area_title.pack(padx=10, pady=10, anchor='center', side='top')

        self.internet_area = ctk.CTkFrame(self.data_frame)

        self.internet_area_title = ctk.CTkLabel(self.internet_area, text=t('category.internet'))
        self.internet_area_title.pack(padx=10, pady=10, anchor='center', side='top')

        self.games_area = ctk.CTkFrame(self.data_frame)

        self.games_area_title = ctk.CTkLabel(self.games_area, text=t('category.games'))
        self.games_area_title.pack(padx=10, pady=10, anchor='center', side='top')

        self.imaging_area = ctk.CTkFrame(self.data_frame)

        self.imaging_area_title = ctk.CTkLabel(self.imaging_area, text=t('category.imaging'))
        self.imaging_area_title.pack(padx=10, pady=10, anchor='center', side='top')

        self.media_area = ctk.CTkFrame(self.data_frame)

        self.media_area_title = ctk.CTkLabel(self.media_area, text=t('category.media'))
        self.media_area_title.pack(padx=10, pady=10, anchor='center', side='top')

        self.online_storages_area = ctk.CTkFrame(self.data_frame)

        self.online_storages_area_title = ctk.CTkLabel(self.online_storages_area, text=t('category.online_storages'))
        self.online_storages_area_title.pack(padx=10, pady=10, anchor='center', side='top')

        self.productivity_area = ctk.CTkFrame(self.data_frame)

        self.productivity_area_title = ctk.CTkLabel(self.productivity_area, text=t('category.productivity'))
        self.productivity_area_title.pack(padx=10, pady=10, anchor='center', side='top')

        self.other_area = ctk.CTkFrame(self.data_frame)

        self.other_area_title = ctk.CTkLabel(self.other_area, text=t('category.other'))
        self.other_area_title.pack(padx=10, pady=10, anchor='center', side='top')

        self.server_area = ctk.CTkFrame(self.data_frame)

        self.server_area_title = ctk.CTkLabel(self.server_area, text=t('category.server'))
        self.server_area_title.pack(padx=10, pady=10, anchor='center', side='top')

        self.security_area = ctk.CTkFrame(self.data_frame)

        self.security_area_title = ctk.CTkLabel(self.security_area, text=t('category.security'))
        self.security_area_title.pack(padx=10, pady=10, anchor='center', side='top')

        self.system_tools_area = ctk.CTkFrame(self.data_frame)

        self.system_tools_area_title = ctk.CTkLabel(self.system_tools_area, text=t('category.system_tools'))
        self.system_tools_area_title.pack(padx=10, pady=10, anchor='center', side='top')

        self.social_medias_area = ctk.CTkFrame(self.data_frame)

        self.social_medias_area_title = ctk.CTkLabel(self.social_medias_area, text=t('category.social'))
        self.social_medias_area_title.pack(padx=10, pady=10, anchor='center', side='top')

        self.utilities_area = ctk.CTkFrame(self.data_frame)

        self.utilities_area_title = ctk.CTkLabel(self.utilities_area, text=t('category.utilities'))
        self.utilities_area_title.pack(padx=10, pady=10, anchor='center', side='top')

        self.message_label = ctk.CTkLabel(self, text=t('options.message_area'))
        self.message_label.pack(padx=10, pady=10, anchor='sw', side='left')

        self.button_run = ctk.CTkButton(self, text=t('options.run'), command=self.run)
        self.button_run.pack(padx=10, pady=10, anchor='se', side='right')

        self.switch_update = ctk.CTkSwitch(self, text=t('options.update_all'))
        self.switch_update.pack(padx=10, pady=10, anchor='se', side='right')
        self.switch_update.select()  # Default to selected

        self.update()

        self.json_data = {}
        self.installed_programs = []
        self._display_mode = 'install'
        self._layout_columns = None
        self._package_executor = ThreadPoolExecutor(max_workers=3)
        self.data_frame.bind('<Configure>', self._on_data_frame_resize, add='+')

        self._is_loading = False
        self._loading_install_json = True
        self._loading_function_json = True
        self._loading_installed_programs = True

        self._update_loading_state()
        self.after(100, self.load_json_install_files)  # Load JSON files after a short delay to ensure the GUI is initialized
        self.after(100, self.load_json_function_files)  # Load JSON files after a short delay to ensure the GUI is initialized
        self.after(100, self.load_installed_programs)

    def _update_loading_state(self):
        self._is_loading = any((
            self._loading_install_json,
            self._loading_function_json,
            self._loading_installed_programs,
        ))
        self.configure(cursor='watch' if self._is_loading else '')
        self.button_run.configure(state='disabled' if self._is_loading else 'normal')
        self.update_idletasks()


    def update_options_button(self, selected_button):
        buttons = {
            'install_option': self.install_option,
            'uninstall_option': self.uninstall_option,
            'function_option': self.function_options,
        }
        for name, button in buttons.items():
            selected = name == selected_button
            button.configure(
                fg_color=('#2563EB', '#3B82F6') if selected else ('gray85', 'gray25'),
                hover_color=('#1D4ED8', '#2563EB') if selected else ('gray75', 'gray30'),
                text_color=('white', 'white') if selected else ('gray20', 'gray90'),
                border_color=('#1D4ED8', '#2563EB') if selected else ('gray70', 'gray35'),
                border_width=1,
                corner_radius=8,
                height=36,
                font=ctk.CTkFont(weight='bold' if selected else 'normal'),
            )

    def _configure_data_grid(self, columns):
        for column in range(len(install_json_files)):
            self.data_frame.grid_columnconfigure(column, weight=1 if column < columns else 0)

    def _on_data_frame_resize(self, _event):
        if self._display_mode == 'install':
            self._layout_install_areas()

    def _layout_install_areas(self, force=False):
        visible_areas = []
        seen_areas = set()
        for json_file in install_json_files:
            area = json_file['area']
            if (
                area in seen_areas
                or name() not in json_file['system']
                or json_file['name'] not in self.json_data
            ):
                continue
            frame = getattr(self, area, None)
            if frame is not None:
                visible_areas.append(frame)
                seen_areas.add(area)

        width = self.data_frame.winfo_width()
        if width <= 1:
            width = self.data_frame.winfo_reqwidth()
        columns = max(1, width // 260)
        if not force and columns == self._layout_columns:
            return len(visible_areas)

        self._configure_data_grid(columns)
        for index, frame in enumerate(visible_areas):
            frame.grid(
                row=index // columns,
                column=index % columns,
                padx=10,
                pady=10,
                sticky='nsew',
            )
        self._layout_columns = columns
        return len(visible_areas)


    def _is_alive(self):
        try:
            return bool(self.winfo_exists())
        except tk.TclError:
            return False


    def load_json_install_files(self):
        if not self._is_alive():
            return
        self._loading_install_json = True
        self._update_loading_state()
        self.message_label.configure(text=t('status.loading_install_files'))
        try:
            future = self._package_executor.submit(self._fetch_json_files, install_json_files)
        except Exception as exception:
            self._loading_install_json = False
            self._update_loading_state()
            error(f"Failed to load install JSON files: {exception}")
            self.message_label.configure(text=t('status.install_load_failed'))
            return
        future.add_done_callback(
            lambda completed: self._schedule_json_load_finish(completed, self._finish_install_json_load)
        )

    @staticmethod
    def _fetch_json_files(json_files):
        with ThreadPoolExecutor(max_workers=min(4, len(json_files))) as executor:
            results = executor.map(OptionsScreen._fetch_json_file, json_files)
            return {
                json_file['name']: data
                for json_file, data in zip(json_files, results)
                if data is not None
            }

    @staticmethod
    def _fetch_json_file(json_file):
        if name() not in json_file['system']:
            return None
        try:
            data = read_system_json(json_file['file'], json_file.get('subfolder', 'categories'))
            if isinstance(data, dict) and isinstance(data.get('data'), list):
                data = data['data']
            info(f"Loaded {json_file['name']} JSON file successfully.")
            return data
        except Exception as exception:
            error(f"Failed to load {json_file['name']} JSON file: {exception}")
            return None

    def _schedule_json_load_finish(self, future, callback):
        try:
            self.after(0, callback, future)
        except tk.TclError:
            return

    def _finish_install_json_load(self, future):
        if not self._is_alive():
            return
        try:
            self.json_data_read = future.result()
            for json_file in install_json_files:
                category = json_file['name']
                if category not in self.json_data_read:
                    continue
                try:
                    area_frame = getattr(self, json_file['area'])
                except AttributeError as exception:
                    error(f"Failed to access area frame for {category}: {exception}")
                    continue
                data = self.json_data_read[category]
                self.json_data[category] = data
                self.generate_checkboxes(data, area_frame, category)

            if self._display_mode == 'install':
                self._show_install_areas()
            else:
                self.message_label.configure(
                    text=t('status.loaded_json_files', count=len(self.json_data_read))
                )
        except Exception as exception:
            error(f"Failed to finish loading install JSON files: {exception}")
            self.message_label.configure(text=t('status.install_load_failed'))
        finally:
            self._loading_install_json = False
            if self._is_alive():
                self._update_loading_state()


    def generate_checkboxes(self, data: Any, area_frame: ctk.CTkFrame, category_name: str):
        """Generate checkboxes from data and add real-time update callback"""
        if isinstance(data, list):
            for idx, item in enumerate(data):
                if isinstance(item, dict) and 'name' in item:
                    def create_callback(cat_name, item_idx, checkbox):
                        def on_checkbox_change():
                            if cat_name in self.json_data and isinstance(self.json_data[cat_name], list):
                                if item_idx < len(self.json_data[cat_name]):
                                    self.json_data[cat_name][item_idx]['checkbox'] = bool(checkbox.get())
                        return on_checkbox_change

                    checkbox = ctk.CTkCheckBox(
                        area_frame,
                        text=item['name'],
                        command=lambda: None
                    )
                    checkbox.configure(command=create_callback(category_name, idx, checkbox))
                    if item.get('checkbox', False):
                        checkbox.select()
                    checkbox.pack(padx=10, pady=5, fill='x')


    def load_json_function_files(self):
        """Load JSON function files and generate UI elements"""
        if not self._is_alive():
            return
        self._loading_function_json = True
        self._update_loading_state()
        self.message_label.configure(text=t('status.loading_functions'))
        try:
            future = self._package_executor.submit(self._fetch_json_files, functions_json_files)
        except Exception as exception:
            self._loading_function_json = False
            self._update_loading_state()
            error(f"Failed to load function JSON files: {exception}")
            self.message_label.configure(text=t('status.functions_load_failed'))
            return
        future.add_done_callback(
            lambda completed: self._schedule_json_load_finish(completed, self._finish_function_json_load)
        )

    def _finish_function_json_load(self, future):
        if not self._is_alive():
            return
        try:
            self.json_data.update(future.result())
        except Exception as exception:
            error(f"Failed to finish loading function JSON files: {exception}")
            self.message_label.configure(text=t('status.functions_load_failed'))
        finally:
            self._loading_function_json = False
            if self._is_alive():
                self._update_loading_state()
                if self._display_mode == 'function':
                    self.show_function_options()

    def load_installed_programs(self):
        if not self._is_alive():
            return
        self._loading_installed_programs = True
        self._update_loading_state()
        self.message_label.configure(text=t('status.loading_installed', system=name()))
        try:
            future = self._package_executor.submit(self._list_installed_programs)
        except Exception as exception:
            self._loading_installed_programs = False
            self._update_loading_state()
            error(f"Failed to load installed programs: {exception}")
            self.message_label.configure(text=t('status.installed_load_failed'))
            return
        future.add_done_callback(self._schedule_installed_programs_finish)

    def _schedule_installed_programs_finish(self, future):
        try:
            self.after(0, self._finish_installed_programs_load, future)
        except tk.TclError:
            return

    def _finish_installed_programs_load(self, future):
        if not self._is_alive():
            return
        loaded = False
        try:
            self.installed_programs = future.result()
            loaded = True
            if not self._is_alive():
                return
            self.message_label.configure(text=t('status.loaded_installed', count=len(self.installed_programs)))
        except Exception as exception:
            error(f"Failed to load installed programs: {exception}")
            if self._is_alive():
                self.message_label.configure(text=t('status.installed_load_failed'))
        finally:
            self._loading_installed_programs = False
            if self._is_alive():
                self._update_loading_state()
                if loaded and self._display_mode == 'uninstall':
                    self.show_uninstall_options()

    def _list_installed_programs(self):
        if name() == 'Windows' and shutil.which('winget'):
            return self._parse_winget_output(self._run_package_command(['winget', 'list', '--accept-source-agreements']))

        if name() == 'Linux':
            if shutil.which('dpkg-query'):
                return self._parse_simple_output(self._run_package_command(['dpkg-query', '-W', '-f=${binary:Package}\t${Version}\n']), '\t')
            if shutil.which('pacman'):
                return self._parse_simple_output(self._run_package_command(['pacman', '-Qq']))
            if shutil.which('rpm'):
                return self._parse_simple_output(self._run_package_command(['rpm', '-qa', '--qf', '%{NAME}\t%{VERSION}\n']), '\t')
        return []

    @staticmethod
    def _run_package_command(command):
        process = run(command, capture_output=True, text=True, encoding='utf-8', errors='ignore')
        return process.stdout or ''

    @staticmethod
    def _parse_simple_output(output, separator=None):
        packages = []
        seen = set()
        for line in output.splitlines():
            fields = line.split(separator, 1) if separator else line.split()
            value = fields[0].strip() if fields else ''
            if value and value.lower() not in seen:
                seen.add(value.lower())
                packages.append({'name': value, 'id': value, 'type': 'uninstall', 'checkbox': False})
        return sorted(packages, key=lambda item: item['name'].lower())

    @staticmethod
    def _parse_winget_output(output):
        packages = []
        seen = set()
        for line in output.splitlines():
            if not line.strip() or set(line.strip()) <= {'-', ' '}:
                continue
            columns = re.split(r'\s{2,}', line.strip())
            if len(columns) < 2 or columns[0].lower() in {'name', 'nome'}:
                continue
            package_id = columns[1].strip()
            if package_id.lower() in {'id', 'id.', 'source', 'fonte'} or package_id.lower() in seen:
                continue
            seen.add(package_id.lower())
            packages.append({'name': columns[0].strip(), 'id': package_id, 'type': 'uninstall', 'checkbox': False})
        return sorted(packages, key=lambda item: item['name'].lower())

    def _clear_data_frame(self):
        for widget in self.data_frame.winfo_children():
            grid_forget = getattr(widget, 'grid_forget', None)
            if callable(grid_forget):
                grid_forget()
        if hasattr(self, '_temporary_frame') and self._temporary_frame is not None:
            self._temporary_frame.destroy()
            self._temporary_frame = None

    def _show_checkbox_list(self, title, data, category_name):
        self._clear_data_frame()
        self._configure_data_grid(1)
        self._layout_columns = None
        frame = ctk.CTkFrame(self.data_frame)
        frame.grid(row=0, column=0, padx=10, pady=10, sticky='nsew')
        self._temporary_frame = frame
        ctk.CTkLabel(frame, text=title).pack(padx=10, pady=10, anchor='center')
        self.json_data[category_name] = data
        self.generate_checkboxes(data, frame, category_name)

    def _show_install_areas(self):
        self._clear_data_frame()
        self._layout_columns = None
        visible_index = self._layout_install_areas(force=True)
        self.message_label.configure(text=t('status.loaded_categories', count=visible_index))

    def show_install_options(self):
        self._display_mode = 'install'
        self._show_install_areas()
        self.update_options_button('install_option')
        self.data_frame._parent_canvas.yview_moveto(0)


    def show_uninstall_options(self):
        self._display_mode = 'uninstall'
        self.update_options_button('uninstall_option')
        if self._loading_installed_programs:
            self.message_label.configure(text=t('status.installed_still_loading'))
            return
        self._show_checkbox_list(t('options.installed_programs'), self.installed_programs, 'Uninstall Programs')
        if not self.installed_programs:
            self.message_label.configure(text=t('status.no_installed_programs'))
        self.data_frame._parent_canvas.yview_moveto(0)


    def show_function_options(self):
        self._display_mode = 'function'
        self._show_checkbox_list(t('options.functions'), self.json_data.get('Functions', []), 'Functions')
        self.update_options_button('function_option')
        self.data_frame._parent_canvas.yview_moveto(0)


    def run(self):
        if not self._is_alive():
            return
        self.activate_checkboxes = self.get_selected_options()
        if self.switch_update.get():
            self.activate_checkboxes.append({'name': t('options.update_all'), 'type': 'function', 'id': 'update_programs', 'checkbox': True})
        if not self.activate_checkboxes:
            warning(t('status.no_options_selected'))
            error_notification(t('app.title'), t('status.no_options_selected'))
            self.message_label.configure(text=t('status.no_options_selected'))
            return
        master = self.master
        self.destroy()
        progress.ProgressScreen(master, self.activate_checkboxes)

    def get_selected_options(self):
        return [
            item
            for options in self.json_data.values()
            if isinstance(options, list)
            for item in options
            if isinstance(item, dict) and item.get('checkbox') is True
        ]
