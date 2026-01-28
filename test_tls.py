import traci

traci.start([
    "sumo",
    "-n", "intersection.net.xml",
    "-r", "routes.xml"
])

print("Traffic lights found:", traci.trafficlight.getIDList())

traci.close()
