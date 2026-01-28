import traci

traci.start([
    "sumo",
    "-n", "intersection.net.xml",
    "-r", "routes.xml"
])

tls_id = "B1"

# جلب كل الـ lanes التي تتحكم بها الإشارة
controlled_lanes = traci.trafficlight.getControlledLanes(tls_id)

print("Controlled lanes:")
for lane in controlled_lanes:
    print(lane)

traci.close()
