"""High Voltage Power Supply GUI Control Interface.

This module provides a web-based GUI for controlling and monitoring a high voltage
power supply using NiceGUI framework. It enables real-time monitoring of voltage,
current, and power, as well as automatic power control.

Author: Chen WANG
Email: wangchen@westlake.edu.cn / physicsklaus@outlook.com
GitHub: https://github.com/K1ausWANG
"""

from datetime import datetime
from nicegui import ui
from annealing_control import *
import serial.tools.list_ports


def get_available_ports():
    """Get list of available COM ports.
    
    Returns:
        list: List of available COM port names (e.g., ['COM3', 'COM10'])
    """
    ports = serial.tools.list_ports.comports()
    return [port.device for port in ports]


class PowerSupplyController:
    """Controller class for managing HV power supply connection and monitoring."""
    
    def __init__(self):
        """Initialize the controller with default values."""
        self.port = None
        self.is_connected = False
        self.log_file_prefix = "Power_record"
        self.monitoring_active = False
        
    def get_log_filename(self):
        """Generate log filename with current date.
        
        Returns:
            str: Filename in format 'prefix_YYYYMMDD.txt'
        """
        date_suffix = datetime.now().strftime('%Y%m%d')
        return f"{self.log_file_prefix}_{date_suffix}.txt"
    
    def test_connection(self, port):
        """Test connection to power supply by reading voltage and current.
        
        Args:
            port (str): COM port to test (e.g., 'COM10')
            
        Returns:
            tuple: (success: bool, message: str, voltage: float, current: float)
        """
        try:
            voltage = read_voltage(port=port)
            current = read_current(port=port)
            
            # Check if readings are valid (not NaN or unreasonable values)
            if voltage is not None and current is not None:
                return (True, f"Connection successful!", voltage, current)
            else:
                return (False, "Invalid readings from device", None, None)
                
        except Exception as e:
            return (False, f"Connection failed: {str(e)}", None, None)


# Initialize controller
controller = PowerSupplyController()

# ============================================================================
# GUI Layout
# ============================================================================

ui.label('High Voltage Power Supply Controller').classes('text-2xl font-bold mb-4')

# Connection Panel
with ui.card().classes('w-full mb-4'):
    ui.label('Connection Settings').classes('text-lg font-semibold mb-2')
    
    with ui.row().classes('w-full items-center gap-4'):
        # COM port selection
        available_ports = get_available_ports()
        if not available_ports:
            available_ports = ['No ports detected']
        
        port_select = ui.select(
            available_ports, 
            label='COM Port',
            value=available_ports[0] if available_ports else None
        ).classes('w-40')
        
        # Refresh ports button
        def refresh_ports():
            """Refresh the list of available COM ports."""
            ports = get_available_ports()
            if not ports:
                ports = ['No ports detected']
            port_select.options = ports
            port_select.value = ports[0] if ports else None
            ui.notify('COM ports refreshed', type='info')
        
        ui.button('Refresh', on_click=refresh_ports).props('outline')
        
        # Connection status indicator
        connection_status = ui.label('Disconnected').classes('text-red-500 font-semibold')
        
        # Connect button
        def connect_to_device():
            """Attempt to connect to the selected COM port."""
            selected_port = port_select.value
            
            if selected_port == 'No ports detected':
                ui.notify('Please select a valid COM port', type='negative')
                return
            
            connection_status.text = 'Connecting...'
            connection_status.classes('text-yellow-500 font-semibold', remove='text-red-500 text-green-500')
            
            success, message, voltage, current = controller.test_connection(selected_port)
            
            if success:
                controller.port = selected_port
                controller.is_connected = True
                connection_status.text = f'Connected to {selected_port}'
                connection_status.classes('text-green-500 font-semibold', remove='text-red-500 text-yellow-500')
                ui.notify(f'{message}\nVoltage: {voltage:.2f} V\nCurrent: {current*1e3:.2f} mA', 
                         type='positive', timeout=3000)
            else:
                controller.is_connected = False
                connection_status.text = 'Connection Failed'
                connection_status.classes('text-red-500 font-semibold', remove='text-green-500 text-yellow-500')
                ui.notify(message, type='negative')
        
        ui.button('CONNECT', on_click=connect_to_device).props('color=primary')

# Data Logging Configuration
with ui.card().classes('w-full mb-4'):
    ui.label('Data Logging Settings').classes('text-lg font-semibold mb-2')
    
    with ui.row().classes('w-full items-center gap-4'):
        log_prefix_input = ui.input(
            label='Log File Prefix',
            value='Power_record',
            placeholder='Enter filename prefix'
        ).classes('w-60').on('change', lambda e: setattr(controller, 'log_file_prefix', e.value))
        
        current_filename = ui.label(f'Current file: {controller.get_log_filename()}').classes('text-sm text-gray-600')
        
        # Update filename display when prefix changes
        def update_filename_display():
            """Update the displayed filename."""
            current_filename.text = f'Current file: {controller.get_log_filename()}'
        
        log_prefix_input.on('change', lambda: update_filename_display())

# Initialize line plot for power monitoring
line_plot = ui.line_plot(n=1, limit=40, figsize=(8, 3), update_every=5) \
    .with_legend(['Power'], loc='upper center')

# Control panel for setting target power and voltage step
with ui.card().classes('w-full mb-4'):
    ui.label('Control Parameters').classes('text-lg font-semibold mb-2')
    
    with ui.row().classes('w-full gap-4'):
        target_power = ui.number(
            label='Target Power (W)', 
            value=0.0, 
            min=0, 
            max=10, 
            step=0.1
        ).classes('flex-1')
        
        voltage_step = ui.number(
            label='Voltage Step (V)', 
            value=1.0, 
            min=0, 
            max=100, 
            step=1.0
        ).classes('flex-1')

# Display panel for real-time Voltage, Current, and Power
with ui.card().classes('w-full mb-4'):
    ui.label('Real-time Measurements').classes('text-lg font-semibold mb-2')
    
    with ui.row().classes('w-full gap-4'):
        with ui.column().classes('flex-1 items-center'):
            ui.label('Voltage').classes('text-sm text-gray-600')
            voltage_label = ui.label('0.00 V').classes('text-2xl font-bold text-blue-600')
        
        with ui.column().classes('flex-1 items-center'):
            ui.label('Current').classes('text-sm text-gray-600')
            current_label = ui.label('0.00 mA').classes('text-2xl font-bold text-green-600')
        
        with ui.column().classes('flex-1 items-center'):
            ui.label('Power').classes('text-sm text-gray-600')
            power_label = ui.label('0.00 W').classes('text-2xl font-bold text-red-600')


def update_line_plot() -> None:
    """Update the power monitoring plot and control system.
    
    This function is called periodically to:
    - Read current voltage, current, and power from the HV source
    - Execute power control algorithm
    - Update display labels
    - Log data to file
    - Update the real-time plot
    
    Returns:
        None
    """
    if not controller.is_connected:
        ui.notify('Please connect to a device first', type='warning')
        line_updates.active = False
        line_checkbox.value = False
        return
    
    try:
        now = datetime.now()
        voltage = read_voltage(port=controller.port)
        current = read_current(port=controller.port)
        power = voltage * current
        
        power_control(
            port=controller.port, 
            current_power=power, 
            voltage=voltage, 
            target_power=target_power.value, 
            voltage_step=voltage_step.value
        )
        
        # Update display labels
        voltage_label.text = f'{voltage:.2f} V'
        current_label.text = f'{1e3*current:.2f} mA'
        power_label.text = f'{power:.2f} W'
        
        # Log data to file
        log_filename = controller.get_log_filename()
        with open(log_filename, "a") as f:
            print(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\t{voltage:.2f}\t"
                  f"{1e3*current:.2f}\t{power:.2f}", file=f)

        line_plot.push([now], [[power]])
        
    except Exception as e:
        ui.notify(f'Error reading from device: {str(e)}', type='negative')
        line_updates.active = False
        line_checkbox.value = False
        controller.is_connected = False
        connection_status.text = 'Connection Lost'
        connection_status.classes('text-red-500 font-semibold', remove='text-green-500')


# Timer and checkbox for controlling plot updates
line_updates = ui.timer(1, update_line_plot, active=False)

with ui.card().classes('w-full'):
    with ui.row().classes('items-center gap-4'):
        line_checkbox = ui.checkbox('Start Monitoring').bind_value(line_updates, 'active')
        ui.label('Enable to start real-time monitoring and control').classes('text-sm text-gray-600')

# Author information in the bottom right corner
with ui.footer().classes('bg-transparent'):
    with ui.row().classes('w-full justify-end items-center gap-2 p-2'):
        ui.label('Developed by').classes('text-xs text-gray-500')
        ui.link('Chen WANG', 'https://github.com/K1ausWANG', new_tab=True).classes('text-xs text-blue-500 hover:text-blue-700')
        ui.label('|').classes('text-xs text-gray-400')
        ui.link('wangchen@westlake.edu.cn', 'mailto:wangchen@westlake.edu.cn').classes('text-xs text-gray-500 hover:text-gray-700')

ui.run(port=80, title='HV Power Supply Controller')
