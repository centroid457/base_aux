import hid

for item in hid.enumerate():
    for exclude in ["Logitech", 'A4tech']:
        if exclude in str(item):
            break
        print(f"{item}")

# vid = 0x046d	# Change it for your device
# pid = 0xc534	# Change it for your device
#
# with hid.Device(vid, pid) as h:
# 	print(f'Device manufacturer: {h.manufacturer}')
# 	print(f'Product: {h.product}')
# 	print(f'Serial Number: {h.serial}')
#