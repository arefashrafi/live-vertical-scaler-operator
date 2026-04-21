# live-vertical-scaler-operator

# Requirements

- If deployment contains annotation for startup-boost true then it will run the command to scale during startup for a specified amount of time before it changes back
- Needs to be fault tolerant. if we are restarting the auto scaler it should continue. should not indefinently boost a pod
