# Usage

To use this package, import it:

```python
import pyecoforest
```

## Accessing Additional Metrics

When you use the `EcoforestApi` to retrieve device information, the returned `Device` object now includes additional metrics:

- `temperature_set_point`: The current temperature set point (from the device's status, key: `consigna_temperatura`)
- `water_pressure`: The current water pressure (from the device's stats, key: `Pa`)

### Example

```python
from pyecoforest.api import EcoforestApi

# ...initialize your API as usual...

device = await api.get()

print("Temperature set point:", device.temperature_set_point)
print("Water pressure:", device.water_pressure)
```

These fields are available in addition to all previously documented metrics.
