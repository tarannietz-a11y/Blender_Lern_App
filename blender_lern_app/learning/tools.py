from datetime import date,timedelta
def next_review(repetitions,interval_days,ease,quality):
    if not 0<=quality<=5: raise ValueError("quality muss 0..5 sein")
    if quality<3: repetitions,interval_days=0,1
    else:
        interval_days=1 if repetitions==0 else 6 if repetitions==1 else max(1,round(interval_days*ease))
        repetitions+=1
    ease=max(1.3,ease+0.1-(5-quality)*(0.08+(5-quality)*0.02))
    return {"repetitions":repetitions,"interval_days":interval_days,"ease":ease,"due_at":(date.today()+timedelta(days=interval_days)).isoformat()}
def achievements(progress):
    completed=sum(1 for x in progress.values() if x["completed"]); attempts=sum(x["attempts"] for x in progress.values())
    result=[]
    if completed>=1: result.append("Erster Schritt")
    if completed>=5: result.append("Dranbleiben")
    if attempts>=10: result.append("Übung macht den Meister")
    return result
