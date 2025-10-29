import struct
import serial
import time 

DEVICE_ADDR = 0x01

def CRC16(buf):
    """Calculate the CRC-16 checksum for a given byte sequence.
    
    The function initializes the CRC register to 0xFFFF and processes each byte
    in the input buffer. It performs a bitwise XOR of the CRC register with each
    byte, followed by eight rounds of processing where the CRC register is shifted
    right. If the least significant bit of the shifted register is 1, it is XORed
    with the polynomial 0xA001. Finally, the byte order of the CRC register is
    reversed to match the standard output format.

    Args:
        buf (bytes): The data for which the CRC-16 checksum should be calculated.

    Returns:
        str: The calculated CRC-16 checksum as a 4-character hexadecimal string.
    """
    crc = 0xFFFF
    for byte in buf:
        crc ^= byte
        for _ in range(8):  # Process each bit in the byte
            if (crc & 0x0001) > 0:
                crc = (crc >> 1) ^ 0xA001
            else:
                crc >>= 1
    # Reverse the byte order before returning the result
    crc = ((crc >> 8) & 0xFF) | ((crc << 8) & 0xFF00)
    return f"{crc:04X}"
 

def hex2float(hex_string: str) -> float:
    """
    Convert a hexadecimal string to a floating-point number according to IEEE 754 format.
    
    Args:
        hex_string (str): A hexadecimal string representing the float in IEEE 754 format.
        
    Returns:
        float: The floating-point number represented by the hexadecimal string.
    """
    # Convert the hexadecimal string to bytes
    bytes_data = bytes.fromhex(hex_string)
    
    # Unpack the bytes in big-endian format and return the float
    float_data = struct.unpack('>f', bytes_data)[0]
    return float_data

def float2hex(float_num: float) -> str:
    """
    Convert a floating-point number to a hexadecimal string according to IEEE 754 format.
    
    Args:
        float_num (float): The floating-point number to be converted.
        
    Returns:
        str: The hexadecimal string representing the float in IEEE 754 format.
    """
    # Pack the float into bytes in big-endian format
    bytes_data = struct.pack('>f', float_num)
    
    # Convert the bytes to a hexadecimal string
    hex_string = bytes_data.hex()
    
    return hex_string

def read_voltage(port: str = 'COM3') -> float:
    """
    Read the voltage from the HV source.
    
    Args:
        port (str): The serial port to which the HV source is connected.
        
    Returns:
        float: The voltage read from the HV source.
    """
    # Command to read voltage
    cmd = "01 03 0B 00 00 02 C6 2F"
    
    # Pack the command as a series of bytes
    cmd_bytes = bytes.fromhex(cmd)
    
    with serial.Serial(port, 9600, timeout=1) as ser:
        # Send the command
        ser.write(cmd_bytes)
        # Wait for the response
        time.sleep(0.04)
        # Read the response
        response = ser.read(ser.in_waiting)
        time.sleep(0.04)
        # Convert the response to a hexadecimal string and extract the float bytes
        response_hex = response.hex()
        float_byte = response_hex[6:14]  # Adjusted to extract 4 bytes for the float
    return hex2float(float_byte)

def read_current(port: str = 'COM3') -> float:
    """
    Read the current from the HV source.
    
    Args:
        port (str): The serial port to which the HV source is connected.
        
    Returns:
        float: The current read from the HV source.
    """
    # Command to read current
    cmd = "01 03 0B 02 00 02 67 EF"
    
    # Pack the command as a series of bytes
    cmd_bytes = bytes.fromhex(cmd)
    
    with serial.Serial(port, 9600, timeout=1) as ser:
        # Send the command
        ser.write(cmd_bytes)
        time.sleep(0.04)
        # Read the response
        response = ser.read(ser.in_waiting)
        time.sleep(0.04)
        # Convert the response to a hexadecimal string and extract the float bytes
        response_hex = response.hex()
        float_byte = response_hex[6:14]  # Adjusted to extract 4 bytes for the float
        
    return hex2float(float_byte)
        
def write_voltage(port: str = 'COM3', voltage: float = 100, 
                  vset_address: int = 0x0A05):
    """Write a voltage value to the HV source and confirm the setting.
    
    This function sends a Modbus RTU command to set the voltage on the HV source
    and then sends a confirmation command to apply the setting.

    Args:
        port (str, optional): The serial port to which the HV source is connected.
            Defaults to 'COM3'.
        voltage (float, optional): The voltage to be written in volts. Defaults to 100.
        vset_address (int, optional): The memory address for setting the voltage
            (VSET). Defaults to 0x0A05.

    Returns:
        None
    """
    # Command header and address for setting voltage
    cmd_set_voltage = f"{DEVICE_ADDR:02X} 10 {vset_address:04X} 00 02 04"
    
    # Convert the voltage to IEEE 754 hex format
    voltage_hex = float2hex(voltage)
    
    # Pack the voltage into the command
    cmd_set_voltage += voltage_hex
    
    # Convert the command to bytes
    cmd_set_voltage_bytes = bytes.fromhex(cmd_set_voltage)
    
    # Calculate the CRC checksum for the command
    crc_set_voltage = CRC16(cmd_set_voltage_bytes)

    # Append the CRC checksum to the command
    cmd_set_voltage += crc_set_voltage
    # Convert the final command to bytes
    cmd_set_voltage_bytes = bytes.fromhex(cmd_set_voltage)

    # Command to confirm the setting
    cmd_confirm = "01 10 0A 00 00 01 02 00 01 CD 90"
    
    # Pack the confirm command as a series of bytes
    cmd_confirm_bytes = bytes.fromhex(cmd_confirm)

    with serial.Serial(port, 9600, timeout=1) as ser:
        # Send the command to set voltage
        ser.write(cmd_set_voltage_bytes)
        # Wait for the response
        time.sleep(0.04)
        # Read the response
        response_set_voltage = ser.read(ser.in_waiting)
        
        # Send the command to confirm the setting
        ser.write(cmd_confirm_bytes)
        # Wait for the response
        time.sleep(0.04)
        # Read the response
        response_confirm = ser.read(ser.in_waiting)
        
        # Check if the responses are correct
        if response_set_voltage and response_confirm:
            pass
        else:
            print("No response from device or command failed.")

def power_control(current_power: float, voltage: float, target_power: float = 3.0, 
                  port: str = "COM10", voltage_step: float = 10.0):
    """Control the power of a high-voltage source by adjusting the voltage.
    
    This function decreases the voltage in steps when the current power exceeds
    the target power level.

    Args:
        current_power (float): The current power of the HV source in watts.
        voltage (float): The current voltage of the HV source in volts.
        target_power (float, optional): The target power level for the HV source
            in watts. Defaults to 3.0.
        port (str, optional): The serial port to which the HV source is connected.
            Defaults to "COM10".
        voltage_step (float, optional): The step size for decreasing the voltage
            in volts. Defaults to 10.0.

    Returns:
        None
    """
    if current_power >= target_power:
        new_voltage = max(voltage-voltage_step, 0) 
        write_voltage(port=port, voltage=new_voltage, vset_address=0x0A05)


def ramp_down_voltage(port: str = "COM10", voltage_step: float = 1.0, 
                      time_step: float = 1.0):
    """Linearly decrease the voltage of an HV source to 0 volts.
    
    This function decreases the voltage by a specified step size every time_step
    seconds until the voltage reaches 0.

    Args:
        port (str, optional): The serial port to which the HV source is connected.
            Defaults to "COM10".
        voltage_step (float, optional): The step size for decreasing the voltage
            in volts. Defaults to 1.0.
        time_step (float, optional): The time interval in seconds between each
            voltage decrease. Defaults to 1.0.

    Returns:
        None
    """
    # Read the initial voltage from the HV source
    current_voltage = read_voltage(port=port)
    print(f"Initial voltage: {current_voltage:.2f}")
    # Continue decreasing the voltage until it reaches 0
    while current_voltage > 0:
        # If the remaining voltage is less than the step, set it to 0
        if current_voltage <= voltage_step:
            new_voltage = 0
        else:
            new_voltage = max(current_voltage - voltage_step, 0)
        
        # Write the new voltage to the HV source
        write_voltage(port=port, voltage=new_voltage, vset_address=0x0A05)
        
        # Print the current voltage status
        print(f"Voltage decreased to {new_voltage}V.")
        
        # Wait for the specified time step before the next decrease
        time.sleep(time_step)
        
        # Update the current voltage after the decrease
        current_voltage = new_voltage

if __name__ == '__main__':
    f = open("Power_record.txt","a")
    while True:
        voltage = read_voltage(port="COM10")
        current = read_current(port="COM10")
        power = voltage * current
        print(f"{voltage} V\t{current} A\t{power} W", file=f) 
        power_control(port="COM10", current_power=power, voltage=voltage, target_power=1.5, voltage_step=5.0)
        time.sleep(1)

