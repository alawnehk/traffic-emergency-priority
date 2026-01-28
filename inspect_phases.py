import traci

traci.start([
    "sumo",
    "-n", "intersection.net.xml",
    "-r", "routes.xml"
])

tls_id = traci.trafficlight.getIDList()[0]
logic = traci.trafficlight.getAllProgramLogics(tls_id)[0]

print("TLS ID:", tls_id)
print("Number of phases:", len(logic.phases))

for i, phase in enumerate(logic.phases):
    print(f"Phase {i}: duration={phase.duration}, state={phase.state}")

traci.close()
