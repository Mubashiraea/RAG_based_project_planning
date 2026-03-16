def evaluate_architecture(performance, security, scalability, maintainability, reliability, realtime=False):

    architectures = {

"Event Driven": {
"performance":4,
"security":4,
"scalability":4,
"maintainability":3,
"reliability":4
},

"Microservices": {
"performance":4,
"security":4,
"scalability":4,
"maintainability":4,
"reliability":4
},

"Layered": {
"performance":3,
"security":4,
"scalability":2,
"maintainability":4,
"reliability":3
},

"Space Based": {
"performance":5,
"security":3,
"scalability":3,
"maintainability":2,
"reliability":3
}

}
    

    scores = {}

    for arch, values in architectures.items():

        score = (
            values["performance"] * performance +
            values["security"] * security +
            values["scalability"] * scalability +
            values["maintainability"] * maintainability +
            values["reliability"] * reliability
        )

        # boost event driven if realtime
        if realtime and arch == "Event Driven":
            score += 5

        scores[arch] = score

    best = max(scores, key=scores.get)

    return {
        "scores": scores,
        "recommended_architecture": best
    }