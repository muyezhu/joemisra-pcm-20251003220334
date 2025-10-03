from src.jv1080 import JV1080Patch

class XV5080Patch(JV1080Patch):
    def __init__(self, name, data):
        super().__init__(name, data)
        self.mod_matrix = []
        self.macros = {f'MACRO {i}': 0 for i in range(1, 9)}

    def add_mod(self, source, destination, amount, via=None):
        self.mod_matrix.append({
            'source': source,
            'destination': destination,
            'amount': amount,
            'via': via
        })

    def remove_mod(self, index):
        if 0 <= index < len(self.mod_matrix):
            del self.mod_matrix[index]

    def update_mod(self, index, source=None, destination=None, amount=None, via=None):
        if 0 <= index < len(self.mod_matrix):
            if source is not None:
                self.mod_matrix[index]['source'] = source
            if destination is not None:
                self.mod_matrix[index]['destination'] = destination
            if amount is not None:
                self.mod_matrix[index]['amount'] = amount
            if via is not None:
                self.mod_matrix[index]['via'] = via

    def get_parameter(self, address, visited=None):
        if address in self.macros:
            return self.macros[address]

        if visited is None:
            visited = set()

        if address in visited:
            # Cycle detected, return base value to break the loop
            return self.data.get(address, 0)

        visited.add(address)

        try:
            # Start with the base, unmodulated parameter value
            final_value = self.data.get(address, 0)

            # Apply all relevant modulations
            for mod in self.mod_matrix:
                if mod['destination'] == address:
                    # Get the current value of the modulation source
                    source_value = self.get_parameter(mod['source'], visited)

                    # Apply modulation. For now, a simple additive model.
                    # A more sophisticated model would account for parameter ranges and scaling.
                    final_value += source_value * mod['amount']
            
            return final_value
        finally:
            visited.remove(address)

    def set_parameter(self, address, value):
        if address in self.macros:
            self.macros[address] = value
        elif isinstance(address, tuple) and address[0] == 'mod_matrix':
            # Handle modulation matrix parameters
            _, *parts = address
            if len(parts) == 1:
                command = parts[0]
                if command == 'add':
                    if isinstance(value, dict):
                        self.add_mod(**value)
                elif command == 'remove':
                    if isinstance(value, int):
                        self.remove_mod(value)
            elif len(parts) == 2:
                index, prop = parts
                if isinstance(index, int) and prop in ['source', 'destination', 'amount', 'via']:
                    self.update_mod(index, **{prop: value})
        else:
            # Handle standard parameters
            self.data[address] = value

    def to_sysex(self):
        # Placeholder implementation
        header = [0xF0, 0x41, 0x10, 0x00, 0x00, 0x08, 0x12]
        data = []
        for address, value in self.data.items():
            data.extend(self._address_to_bytes(address))
            data.extend(self._value_to_bytes(value))
        checksum = self._calculate_checksum(data)
        footer = [checksum, 0xF7]
        return header + data + footer

    def _address_to_bytes(self, address):
        return [
            (address >> 21) & 0x7F,
            (address >> 14) & 0x7F,
            (address >> 7) & 0x7F,
            address & 0x7F,
        ]

    def _value_to_bytes(self, value):
        return [value]

    def _calculate_checksum(self, data):
        checksum = 0
        for byte in data:
            checksum += byte
        return 128 - (checksum % 128)
