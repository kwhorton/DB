library(dplyr)
library(tidyr)
library(xlsx)


setwd("D://Barksdale Backup/tb15/")
source("tbsource.R")

roster<-read.csv("roster2031.csv")
teams<-read.csv("allteams.csv")

## Schedule:
#1. Random 8
#2. Scores 8
#3. Random 4
#4. Division 8
#5. Random 8
#6. Division 8
#7. Points 4
#8. Division 8
#9. Division 8
#10. Points 8
#11. Division 4
#12. Division 8
#13. Division 8
#14. Points 4
#15. Random 8
#16. Division 8


#Week 1 Schedule

{
tier1.week1<-teams%>%
  filter(Level=="Tier 1")%>%
  select(Team,Score)%>%
  mutate(Rand=runif(32))%>%
  arrange(desc(Rand))%>%
  mutate(Tourney=rep(1:4,each=8))%>%
  select(-Rand)%>%
  arrange(Tourney,desc(Score))

team.list1<-tier1.week1%>%
  filter(Tourney==1)%>%
  select(Team)%>%
  pull()%>%
  as.character()
team.list2<-tier1.week1%>%
  filter(Tourney==2)%>%
  select(Team)%>%
  pull()%>%
  as.character()
team.list3<-tier1.week1%>%
  filter(Tourney==3)%>%
  select(Team)%>%
  pull()%>%
  as.character()
team.list4<-tier1.week1%>%
  filter(Tourney==4)%>%
  select(Team)%>%
  pull()%>%
  as.character()

tourney1<-run.tourney8(team.list1)
tourney2<-run.tourney8(team.list2)
tourney3<-run.tourney8(team.list3)
tourney4<-run.tourney8(team.list4)

save(tourney1,file="Tier1Week1a")
save(tourney2,file="Tier1Week1b")
save(tourney3,file="Tier1Week1c")
save(tourney4,file="Tier1Week1d")

show.tourney(tourney1)
show.tourney(tourney2)
show.tourney(tourney3)
show.tourney(tourney4)


### Tier 2
tier2.week1<-teams%>%
  filter(Level=="Tier 2")%>%
  select(Team,Score)%>%
  mutate(Rand=runif(32))%>%
  arrange(desc(Rand))%>%
  mutate(Tourney=rep(1:4,each=8))%>%
  select(-Rand)%>%
  arrange(Tourney,desc(Score))

tier2.week1%>%arrange(Tourney,desc(Score))

team.list1<-tier2.week1%>%
  filter(Tourney==1)%>%
  select(Team)%>%
  pull()%>%
  as.character()
team.list2<-tier2.week1%>%
  filter(Tourney==2)%>%
  select(Team)%>%
  pull()%>%
  as.character()
team.list3<-tier2.week1%>%
  filter(Tourney==3)%>%
  select(Team)%>%
  pull()%>%
  as.character()
team.list4<-tier2.week1%>%
  filter(Tourney==4)%>%
  select(Team)%>%
  pull()%>%
  as.character()

tourney1<-run.tourney8(team.list1)
tourney2<-run.tourney8(team.list2)
tourney3<-run.tourney8(team.list3)
tourney4<-run.tourney8(team.list4)

save(tourney1,file="Tier2Week1a")
save(tourney2,file="Tier2Week1b")
save(tourney3,file="Tier2Week1c")
save(tourney4,file="Tier2Week1d")

show.tourney(tourney1)
show.tourney(tourney2)
show.tourney(tourney3)
show.tourney(tourney4)



### Tier 3
tier3.week1<-teams%>%
  filter(Level=="Tier 3")%>%
  select(Team,Score)%>%
  mutate(Rand=runif(32))%>%
  arrange(desc(Rand))%>%
  mutate(Tourney=rep(1:4,each=8))%>%
  select(-Rand)%>%
  arrange(Tourney,desc(Score))

tier3.week1%>%arrange(Tourney,desc(Score))

team.list1<-tier3.week1%>%
  filter(Tourney==1)%>%
  select(Team)%>%
  pull()%>%
  as.character()
team.list2<-tier3.week1%>%
  filter(Tourney==2)%>%
  select(Team)%>%
  pull()%>%
  as.character()
team.list3<-tier3.week1%>%
  filter(Tourney==3)%>%
  select(Team)%>%
  pull()%>%
  as.character()
team.list4<-tier3.week1%>%
  filter(Tourney==4)%>%
  select(Team)%>%
  pull()%>%
  as.character()

tourney1<-run.tourney8(team.list1)
tourney2<-run.tourney8(team.list2)
tourney3<-run.tourney8(team.list3)
tourney4<-run.tourney8(team.list4)

save(tourney1,file="Tier3Week1a")
save(tourney2,file="Tier3Week1b")
save(tourney3,file="Tier3Week1c")
save(tourney4,file="Tier3Week1d")

show.tourney(tourney1)
show.tourney(tourney2)
show.tourney(tourney3)
show.tourney(tourney4)





### Tier 4
tier4.week1<-teams%>%
  filter(Level=="Tier 4")%>%
  select(Team,Score)%>%
  mutate(Rand=runif(32))%>%
  arrange(desc(Rand))%>%
  mutate(Tourney=rep(1:4,each=8))%>%
  select(-Rand)%>%
  arrange(Tourney,desc(Score))

tier4.week1%>%arrange(Tourney,desc(Score))

team.list1<-tier4.week1%>%
  filter(Tourney==1)%>%
  select(Team)%>%
  pull()%>%
  as.character()
team.list2<-tier4.week1%>%
  filter(Tourney==2)%>%
  select(Team)%>%
  pull()%>%
  as.character()
team.list3<-tier4.week1%>%
  filter(Tourney==3)%>%
  select(Team)%>%
  pull()%>%
  as.character()
team.list4<-tier4.week1%>%
  filter(Tourney==4)%>%
  select(Team)%>%
  pull()%>%
  as.character()

tourney1<-run.tourney8(team.list1)
tourney2<-run.tourney8(team.list2)
tourney3<-run.tourney8(team.list3)
tourney4<-run.tourney8(team.list4)

save(tourney1,file="Tier4Week1a")
save(tourney2,file="Tier4Week1b")
save(tourney3,file="Tier4Week1c")
save(tourney4,file="Tier4Week1d")

show.tourney(tourney1)
show.tourney(tourney2)
show.tourney(tourney3)
show.tourney(tourney4)



boxscore1<-update.wl.and.save(1,1)


boxscore2<-update.wl.and.save(1,2)


boxscore3<-update.wl.and.save(1,3)


boxscore4<-update.wl.and.save(1,4)


boxscore.all<-rbind(boxscore1,boxscore2,boxscore3,boxscore4)


week.stats<-roster%>%
  left_join(boxscore.all)%>%
  mutate(Week=1)%>%
  select(1,2,21,3:7,9:20)%>%
  mutate(PerfAim=(Hits+Blocked+Caught)/Throws,
         PerfThrow=1-(Blocked+2*Caught)/(Hits+Blocked+Caught),
         PerfSpeed=Dodges/Targeted,
         PerfHands=(Blocks+2*Catches)/(HitA+Blocks+Catches),
         PerfOff=PerfAim+PerfThrow,
         PerfDef=PerfSpeed+PerfHands,
         PerfTotal=PerfOff+PerfDef)


#for first week
#write.csv(week.stats,"SeasonStats.csv",row.names=F)

#for subsequent weeks
season.stats<-read.csv("SeasonStats.csv")

write.csv(rbind(season.stats,week.stats),"SeasonStats.csv",row.names=F)

## Here I have updated the rosters based on the week's performance
## the label "week1" denotes ratings AFTER week 1

roster.new<-update.roster(roster,boxscore.all)

write.csv(roster.new,"roster2031week1.csv",row.names=F)

teams.new<-update.teams(teams,roster.new)

write.csv(teams.new,"allteamsweek1.csv",row.names=F)

##I already did this for week 1; re-run for subsequent weeks
update.results(wk=1)

##Already done for week 1
get.pow(boxscore.all,1,1)
get.pow(boxscore.all,2,1)
get.pow(boxscore.all,3,1)
get.pow(boxscore.all,4,1)

}

#START OF WEEK 2: Scores 8

{
roster<-read.csv("roster2031week1.csv")
teams<-read.csv("allteamsweek1.csv")

#Get Tier 1 Week 2 team lists
{
tier1.week2<-teams%>%
  filter(Level=="Tier 1")%>%
  arrange(Division,desc(Score))

team.list1<-tier1.week2%>%
  group_by(Division)%>%
  slice(c(1,2))%>%
  arrange(desc(Score))%>%
  select(Team)%>%
  pull()%>%
  as.character()
team.list2<-tier1.week2%>%
  group_by(Division)%>%
  slice(c(3,4))%>%
  arrange(desc(Score))%>%
  select(Team)%>%
  pull()%>%
  as.character()
team.list3<-tier1.week2%>%
  group_by(Division)%>%
  slice(c(5,6))%>%
  arrange(desc(Score))%>%
  select(Team)%>%
  pull()%>%
  as.character()
team.list4<-tier1.week2%>%
  group_by(Division)%>%
  slice(c(7,8))%>%
  arrange(desc(Score))%>%
  select(Team)%>%
  pull()%>%
  as.character()

}

tourney1<-run.tourney8(team.list1)
tourney2<-run.tourney8(team.list2)
tourney3<-run.tourney8(team.list3)
tourney4<-run.tourney8(team.list4)

save(tourney1,file="Tier1Week2a")
save(tourney2,file="Tier1Week2b")
save(tourney3,file="Tier1Week2c")
save(tourney4,file="Tier1Week2d")

show.tourney(tourney1)
show.tourney(tourney2)
show.tourney(tourney3)
show.tourney(tourney4)


#Get Tier 2 Week 2 team lists

{
tier2.week2<-teams%>%
  filter(Level=="Tier 2")%>%
  arrange(Division,desc(Score))

team.list1<-tier2.week2%>%
  group_by(Division)%>%
  slice(c(1,2))%>%
  arrange(desc(Score))%>%
  select(Team)%>%
  pull()%>%
  as.character()
team.list2<-tier2.week2%>%
  group_by(Division)%>%
  slice(c(3,4))%>%
  arrange(desc(Score))%>%
  select(Team)%>%
  pull()%>%
  as.character()
team.list3<-tier2.week2%>%
  group_by(Division)%>%
  slice(c(5,6))%>%
  arrange(desc(Score))%>%
  select(Team)%>%
  pull()%>%
  as.character()
team.list4<-tier2.week2%>%
  group_by(Division)%>%
  slice(c(7,8))%>%
  arrange(desc(Score))%>%
  select(Team)%>%
  pull()%>%
  as.character()
}

tourney1<-run.tourney8(team.list1)
tourney2<-run.tourney8(team.list2)
tourney3<-run.tourney8(team.list3)
tourney4<-run.tourney8(team.list4)

save(tourney1,file="Tier2Week2a")
save(tourney2,file="Tier2Week2b")
save(tourney3,file="Tier2Week2c")
save(tourney4,file="Tier2Week2d")

show.tourney(tourney1)
show.tourney(tourney2)
show.tourney(tourney3)
show.tourney(tourney4)


#Get Tier 3 Week 2 team lists

{
  tier3.week2<-teams%>%
    filter(Level=="Tier 3")%>%
    arrange(Division,desc(Score))
  
  team.list1<-tier3.week2%>%
    group_by(Division)%>%
    slice(c(1,2))%>%
    arrange(desc(Score))%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list2<-tier3.week2%>%
    group_by(Division)%>%
    slice(c(3,4))%>%
    arrange(desc(Score))%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list3<-tier3.week2%>%
    group_by(Division)%>%
    slice(c(5,6))%>%
    arrange(desc(Score))%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list4<-tier3.week2%>%
    group_by(Division)%>%
    slice(c(7,8))%>%
    arrange(desc(Score))%>%
    select(Team)%>%
    pull()%>%
    as.character()
}


tourney1<-run.tourney8(team.list1)
tourney2<-run.tourney8(team.list2)
tourney3<-run.tourney8(team.list3)
tourney4<-run.tourney8(team.list4)

save(tourney1,file="Tier3Week2a")
save(tourney2,file="Tier3Week2b")
save(tourney3,file="Tier3Week2c")
save(tourney4,file="Tier3Week2d")

show.tourney(tourney1)
show.tourney(tourney2)
show.tourney(tourney3)
show.tourney(tourney4)


#Get Tier 4 Week 2 team lists

{
  tier4.week2<-teams%>%
    filter(Level=="Tier 4")%>%
    arrange(Division,desc(Score))
  
  team.list1<-tier4.week2%>%
    group_by(Division)%>%
    slice(c(1,2))%>%
    arrange(desc(Score))%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list2<-tier4.week2%>%
    group_by(Division)%>%
    slice(c(3,4))%>%
    arrange(desc(Score))%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list3<-tier4.week2%>%
    group_by(Division)%>%
    slice(c(5,6))%>%
    arrange(desc(Score))%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list4<-tier4.week2%>%
    group_by(Division)%>%
    slice(c(7,8))%>%
    arrange(desc(Score))%>%
    select(Team)%>%
    pull()%>%
    as.character()
}

tourney1<-run.tourney8(team.list1)
tourney2<-run.tourney8(team.list2)
tourney3<-run.tourney8(team.list3)
tourney4<-run.tourney8(team.list4)

save(tourney1,file="Tier4Week2a")
save(tourney2,file="Tier4Week2b")
save(tourney3,file="Tier4Week2c")
save(tourney4,file="Tier4Week2d")

show.tourney(tourney1)
show.tourney(tourney2)
show.tourney(tourney3)
show.tourney(tourney4)





boxscore1<-update.wl.and.save(2,1)


boxscore2<-update.wl.and.save(2,2)


boxscore3<-update.wl.and.save(2,3)


boxscore4<-update.wl.and.save(2,4)


boxscore.all<-rbind(boxscore1,boxscore2,boxscore3,boxscore4)


week.stats<-roster%>%
  left_join(boxscore.all)%>%
  mutate(Week=2)%>%
  select(1,2,21,3:7,9:20)%>%
  mutate(PerfAim=(Hits+Blocked+Caught)/Throws,
         PerfThrow=1-(Blocked+2*Caught)/(Hits+Blocked+Caught),
         PerfSpeed=Dodges/Targeted,
         PerfHands=(Blocks+2*Catches)/(HitA+Blocks+Catches),
         PerfOff=PerfAim+PerfThrow,
         PerfDef=PerfSpeed+PerfHands,
         PerfTotal=PerfOff+PerfDef)


#for first week
#write.csv(week.stats,"SeasonStats.csv",row.names=F)

#for subsequent weeks
season.stats<-read.csv("SeasonStats.csv")

write.csv(rbind(season.stats,week.stats),"SeasonStats.csv",row.names=F)

## Here I have updated the rosters based on the week's performance
## the label "week1" denotes ratings AFTER week 1

roster.new<-update.roster(roster,boxscore.all)

write.csv(roster.new,"roster2031week2.csv",row.names=F)

teams.new<-update.teams(teams,roster.new)

write.csv(teams.new,"allteamsweek2.csv",row.names=F)

##I already did this for week 1; re-run for subsequent weeks
update.results(wk=2)

##Already done for week 1
tmp<-get.pow(boxscore.all,1,2)
write.xlsx(tmp,"powweek2.xlsx",sheetName="Tier 1",append=F)
tmp<-get.pow(boxscore.all,2,2)
write.xlsx(tmp,"powweek2.xlsx",sheetName="Tier 2",append=T)
tmp<-get.pow(boxscore.all,3,2)
write.xlsx(tmp,"powweek2.xlsx",sheetName="Tier 3",append=T)
tmp<-get.pow(boxscore.all,4,2)
write.xlsx(tmp,"powweek2.xlsx",sheetName="Tier 4",append=T)


tmp<-get.pow.running(1)
write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 1",append=F)
tmp<-get.pow.running(2)
write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 2",append=T)
tmp<-get.pow.running(3)
write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 3",append=T)
tmp<-get.pow.running(4)
write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 4",append=T)

load("results.all")

standings<-results%>%
  mutate(Week=paste("W",Week,sep=""))%>%
  left_join(teams)%>%
  select(1,2,6,8,3,4)%>%
  spread(Week,Points)%>%
  mutate(Score=round(Score,1))%>%
  mutate(Total=W1+W2)%>%
  arrange(Tier,Division,desc(Total))


#Write the standings into something more readable  
write.csv(standings,"standings.csv",row.names=F)

tiers<-c("Tier 1","Tier 2","Tier 3","Tier 4")
divs<-c("West","South","Midwest","East")

i<-1
for(tier in tiers){
  tmp<-standings%>%
    filter(Tier==tier)
  tmp2<-rbind(tmp[1:8,],rep("",ncol(tmp)),tmp[9:16,],
              rep("",ncol(tmp)),tmp[17:24,],
              rep("",ncol(tmp)),tmp[25:32,])
  write.xlsx(tmp2,"Standings.xlsx",sheetName=tier,append=ifelse(i==1,F,T))
  i<-i+1
}

}


#START OF WEEK 3: Random 4
{
roster<-read.csv("roster2031week2.csv")
teams<-read.csv("allteamsweek2.csv")

load("results.all")

#Get Tier 1 Week 3 team lists
{
  tier1.week3<-teams%>%
    filter(Level=="Tier 1")%>%
    select(Team,Score)%>%
    mutate(Rand=runif(32))%>%
    arrange(desc(Rand))%>%
    mutate(Tourney=rep(1:8,each=4))%>%
    select(-Rand)%>%
    arrange(Tourney,desc(Score))
  
  team.list1<-tier1.week3%>%
    filter(Tourney==1)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list2<-tier1.week3%>%
    filter(Tourney==2)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list3<-tier1.week3%>%
    filter(Tourney==3)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list4<-tier1.week3%>%
    filter(Tourney==4)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list5<-tier1.week3%>%
    filter(Tourney==5)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list6<-tier1.week3%>%
    filter(Tourney==6)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list7<-tier1.week3%>%
    filter(Tourney==7)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list8<-tier1.week3%>%
    filter(Tourney==8)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  
}

for(i in 1:8) assign(paste("tourney",i,sep=""),run.tourney4(get(paste("team.list",i,sep=""))))

ltrs<-c("a","b","c","d","e","f","g","h")
for(i in 1:8) save(list=paste("tourney",i,sep=""),file=paste("Tier1Week3",ltrs[i],sep=""))

show.tourney4(tourney1)


#Get Tier 2 Week 3 team lists
{
  tier2.week3<-teams%>%
    filter(Level=="Tier 2")%>%
    select(Team,Score)%>%
    mutate(Rand=runif(32))%>%
    arrange(desc(Rand))%>%
    mutate(Tourney=rep(1:8,each=4))%>%
    select(-Rand)%>%
    arrange(Tourney,desc(Score))
  
  team.list1<-tier2.week3%>%
    filter(Tourney==1)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list2<-tier2.week3%>%
    filter(Tourney==2)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list3<-tier2.week3%>%
    filter(Tourney==3)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list4<-tier2.week3%>%
    filter(Tourney==4)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list5<-tier2.week3%>%
    filter(Tourney==5)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list6<-tier2.week3%>%
    filter(Tourney==6)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list7<-tier2.week3%>%
    filter(Tourney==7)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list8<-tier2.week3%>%
    filter(Tourney==8)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  
}

tourney1<-run.tourney4(team.list1)
tourney2<-run.tourney4(team.list2)
tourney3<-run.tourney4(team.list3)
tourney4<-run.tourney4(team.list4)
tourney5<-run.tourney4(team.list5)
tourney6<-run.tourney4(team.list6)
tourney7<-run.tourney4(team.list7)
tourney8<-run.tourney4(team.list8)

save(tourney1,file="Tier2Week3a")
save(tourney2,file="Tier2Week3b")
save(tourney3,file="Tier2Week3c")
save(tourney4,file="Tier2Week3d")
save(tourney5,file="Tier2Week3e")
save(tourney6,file="Tier2Week3f")
save(tourney7,file="Tier2Week3g")
save(tourney8,file="Tier2Week3h")

show.tourney4(tourney1)
show.tourney4(tourney2)
show.tourney4(tourney3)
show.tourney4(tourney4)
show.tourney4(tourney5)
show.tourney4(tourney6)
show.tourney4(tourney7)
show.tourney4(tourney8)




#Get Tier 3 Week 3 team lists
{
  tier3.week3<-teams%>%
    filter(Level=="Tier 3")%>%
    select(Team,Score)%>%
    mutate(Rand=runif(32))%>%
    arrange(desc(Rand))%>%
    mutate(Tourney=rep(1:8,each=4))%>%
    select(-Rand)%>%
    arrange(Tourney,desc(Score))
  
  team.list1<-tier3.week3%>%
    filter(Tourney==1)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list2<-tier3.week3%>%
    filter(Tourney==2)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list3<-tier3.week3%>%
    filter(Tourney==3)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list4<-tier3.week3%>%
    filter(Tourney==4)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list5<-tier3.week3%>%
    filter(Tourney==5)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list6<-tier3.week3%>%
    filter(Tourney==6)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list7<-tier3.week3%>%
    filter(Tourney==7)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list8<-tier3.week3%>%
    filter(Tourney==8)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  
}

tourney1<-run.tourney4(team.list1)
tourney2<-run.tourney4(team.list2)
tourney3<-run.tourney4(team.list3)
tourney4<-run.tourney4(team.list4)
tourney5<-run.tourney4(team.list5)
tourney6<-run.tourney4(team.list6)
tourney7<-run.tourney4(team.list7)
tourney8<-run.tourney4(team.list8)

save(tourney1,file="Tier3Week3a")
save(tourney2,file="Tier3Week3b")
save(tourney3,file="Tier3Week3c")
save(tourney4,file="Tier3Week3d")
save(tourney5,file="Tier3Week3e")
save(tourney6,file="Tier3Week3f")
save(tourney7,file="Tier3Week3g")
save(tourney8,file="Tier3Week3h")

show.tourney4(tourney1)
show.tourney4(tourney2)
show.tourney4(tourney3)
show.tourney4(tourney4)
show.tourney4(tourney5)
show.tourney4(tourney6)
show.tourney4(tourney7)
show.tourney4(tourney8)



#Get Tier 4 Week 3 team lists
{
  tier4.week3<-teams%>%
    filter(Level=="Tier 4")%>%
    select(Team,Score)%>%
    mutate(Rand=runif(32))%>%
    arrange(desc(Rand))%>%
    mutate(Tourney=rep(1:8,each=4))%>%
    select(-Rand)%>%
    arrange(Tourney,desc(Score))
  
  team.list1<-tier4.week3%>%
    filter(Tourney==1)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list2<-tier4.week3%>%
    filter(Tourney==2)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list3<-tier4.week3%>%
    filter(Tourney==3)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list4<-tier4.week3%>%
    filter(Tourney==4)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list5<-tier4.week3%>%
    filter(Tourney==5)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list6<-tier4.week3%>%
    filter(Tourney==6)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list7<-tier4.week3%>%
    filter(Tourney==7)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  team.list8<-tier4.week3%>%
    filter(Tourney==8)%>%
    select(Team)%>%
    pull()%>%
    as.character()
  
}

tourney1<-run.tourney4(team.list1)
tourney2<-run.tourney4(team.list2)
tourney3<-run.tourney4(team.list3)
tourney4<-run.tourney4(team.list4)
tourney5<-run.tourney4(team.list5)
tourney6<-run.tourney4(team.list6)
tourney7<-run.tourney4(team.list7)
tourney8<-run.tourney4(team.list8)

save(tourney1,file="Tier4Week3a")
save(tourney2,file="Tier4Week3b")
save(tourney3,file="Tier4Week3c")
save(tourney4,file="Tier4Week3d")
save(tourney5,file="Tier4Week3e")
save(tourney6,file="Tier4Week3f")
save(tourney7,file="Tier4Week3g")
save(tourney8,file="Tier4Week3h")

show.tourney4(tourney1)
show.tourney4(tourney2)
show.tourney4(tourney3)
show.tourney4(tourney4)
show.tourney4(tourney5)
show.tourney4(tourney6)
show.tourney4(tourney7)
show.tourney4(tourney8)





boxscore1<-update.wl.and.save(3,1)


boxscore2<-update.wl.and.save(3,2)


boxscore3<-update.wl.and.save(3,3)


boxscore4<-update.wl.and.save(3,4)


boxscore.all<-rbind(boxscore1,boxscore2,boxscore3,boxscore4)


week.stats<-roster%>%
  left_join(boxscore.all)%>%
  mutate(Week=3)%>%
  select(1,2,21,3:7,9:20)%>%
  mutate(PerfAim=(Hits+Blocked+Caught)/Throws,
         PerfThrow=1-(Blocked+2*Caught)/(Hits+Blocked+Caught),
         PerfSpeed=Dodges/Targeted,
         PerfHands=(Blocks+2*Catches)/(HitA+Blocks+Catches),
         PerfOff=PerfAim+PerfThrow,
         PerfDef=PerfSpeed+PerfHands,
         PerfTotal=PerfOff+PerfDef)


#for first week
#write.csv(week.stats,"SeasonStats.csv",row.names=F)

#for subsequent weeks
season.stats<-read.csv("SeasonStats.csv")

write.csv(rbind(season.stats,week.stats),"SeasonStats.csv",row.names=F)

## Here I have updated the rosters based on the week's performance
## the label "week1" denotes ratings AFTER week 1

roster.new<-update.roster(roster,boxscore.all)

write.csv(roster.new,"roster2031week3.csv",row.names=F)

teams.new<-update.teams(teams,roster.new)

write.csv(teams.new,"allteamsweek3.csv",row.names=F)

update.results(wk=3)

##Already done for week 1
tmp<-get.pow(boxscore.all,1,3)
write.xlsx(tmp,"powweek3.xlsx",sheetName="Tier 1",append=F)
tmp<-get.pow(boxscore.all,2,3)
write.xlsx(tmp,"powweek3.xlsx",sheetName="Tier 2",append=T)
tmp<-get.pow(boxscore.all,3,3)
write.xlsx(tmp,"powweek3.xlsx",sheetName="Tier 3",append=T)
tmp<-get.pow(boxscore.all,4,3)
write.xlsx(tmp,"powweek3.xlsx",sheetName="Tier 4",append=T)


tmp<-get.pow.running(1)
write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 1",append=F)
tmp<-get.pow.running(2)
write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 2",append=T)
tmp<-get.pow.running(3)
write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 3",append=T)
tmp<-get.pow.running(4)
write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 4",append=T)

load("results.all")

standings<-results%>%
  mutate(Week=paste("W",Week,sep=""))%>%
  left_join(teams)%>%
  select(1,2,6,8,3,4)%>%
  spread(Week,Points)%>%
  mutate(Score=round(Score,1))%>%
  mutate(Total=W1+W2)%>%
  arrange(Tier,Division,desc(Total))


#Write the standings into something more readable  
write.csv(standings,"standings.csv",row.names=F)

tiers<-c("Tier 1","Tier 2","Tier 3","Tier 4")
divs<-c("West","South","Midwest","East")

i<-1
for(tier in tiers){
  tmp<-standings%>%
    filter(Tier==tier)
  tmp2<-rbind(tmp[1:8,],rep("",ncol(tmp)),tmp[9:16,],
              rep("",ncol(tmp)),tmp[17:24,],
              rep("",ncol(tmp)),tmp[25:32,])
  write.xlsx(tmp2,"Standings.xlsx",sheetName=tier,append=ifelse(i==1,F,T))
  i<-i+1
}

}

#START OF WEEK 4: Division 8
{
  roster<-read.csv("roster2031week3.csv")
  teams<-read.csv("allteamsweek3.csv")
  
  load("results.all")
  
  #Get Tier 1 Week 4 team lists
    divs<-c("West","South","Midwest","East")
    for(i in 1:4){
      team.list<-teams%>%
        filter(Level=="Tier 1",Division==divs[i])%>%
        select(Team,Score)%>%
        arrange(desc(Score))%>%
        select(Team)%>%
        pull()%>%
        as.character()
      assign(paste0("team.list",i),team.list)
    }

  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier1Week4",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  #Get Tier 2 Week 4 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 2",Division==divs[i])%>%
      select(Team,Score)%>%
      arrange(desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier2Week4",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  #Get Tier 3 Week 4 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 3",Division==divs[i])%>%
      select(Team,Score)%>%
      arrange(desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier3Week4",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  #Get Tier 4 Week 4 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 4",Division==divs[i])%>%
      select(Team,Score)%>%
      arrange(desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier4Week4",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  
  
  
  
  boxscore1<-update.wl.and.save(4,1)
  
  
  boxscore2<-update.wl.and.save(4,2)
  
  
  boxscore3<-update.wl.and.save(4,3)
  
  
  boxscore4<-update.wl.and.save(4,4)
  
  
  boxscore.all<-rbind(boxscore1,boxscore2,boxscore3,boxscore4)
  
  
  week.stats<-roster%>%
    left_join(boxscore.all)%>%
    mutate(Week=4)%>%
    select(1,2,21,3:7,9:20)%>%
    mutate(PerfAim=(Hits+Blocked+Caught)/Throws,
           PerfThrow=1-(Blocked+2*Caught)/(Hits+Blocked+Caught),
           PerfSpeed=Dodges/Targeted,
           PerfHands=(Blocks+2*Catches)/(HitA+Blocks+Catches),
           PerfOff=PerfAim+PerfThrow,
           PerfDef=PerfSpeed+PerfHands,
           PerfTotal=PerfOff+PerfDef)
  
  
  #for first week
  #write.csv(week.stats,"SeasonStats.csv",row.names=F)
  
  #for subsequent weeks
  season.stats<-read.csv("SeasonStats.csv")
  
  write.csv(rbind(season.stats,week.stats),"SeasonStats.csv",row.names=F)
  
  ## Here I have updated the rosters based on the week's performance
  ## the label "week1" denotes ratings AFTER week 1
  
  roster.new<-update.roster(roster,boxscore.all)
  
  write.csv(roster.new,"roster2031week4.csv",row.names=F)
  
  teams.new<-update.teams(teams,roster.new)
  
  write.csv(teams.new,"allteamsweek4.csv",row.names=F)
  
  update.results(wk=4)
  
  ##Already done for week 1
  tmp<-get.pow(boxscore.all,1,4)
  write.xlsx(tmp,"powweek4.xlsx",sheetName="Tier 1",append=F)
  tmp<-get.pow(boxscore.all,2,4)
  write.xlsx(tmp,"powweek4.xlsx",sheetName="Tier 2",append=T)
  tmp<-get.pow(boxscore.all,3,4)
  write.xlsx(tmp,"powweek4.xlsx",sheetName="Tier 3",append=T)
  tmp<-get.pow(boxscore.all,4,4)
  write.xlsx(tmp,"powweek4.xlsx",sheetName="Tier 4",append=T)
  
  
  tmp<-get.pow.running(1)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 1",append=F)
  tmp<-get.pow.running(2)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 2",append=T)
  tmp<-get.pow.running(3)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 3",append=T)
  tmp<-get.pow.running(4)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 4",append=T)
  
  load("results.all")
  
  standings<-results%>%
    mutate(Week=paste("W",Week,sep=""))%>%
    left_join(teams)%>%
    select(1,2,6,8,3,4)%>%
    spread(Week,Points)%>%
    mutate(Score=round(Score,1))%>%
    mutate(Total=W1+W2+W3+W4)%>%
    arrange(Tier,Division,desc(Total))
  
  
  #Write the standings into something more readable  
  write.csv(standings,"standings.csv",row.names=F)
  
  tiers<-c("Tier 1","Tier 2","Tier 3","Tier 4")
  divs<-c("West","South","Midwest","East")
  
  i<-1
  for(tier in tiers){
    tmp<-standings%>%
      filter(Tier==tier)
    tmp2<-rbind(tmp[1:8,],rep("",ncol(tmp)),tmp[9:16,],
                rep("",ncol(tmp)),tmp[17:24,],
                rep("",ncol(tmp)),tmp[25:32,])
    write.xlsx(tmp2,"Standings.xlsx",sheetName=tier,append=ifelse(i==1,F,T))
    
    tmp3<-tmp%>%
      arrange(desc(Total))%>%
      select(1,Total,3:ncol(tmp))
    write.xlsx(tmp3,"Standings.xlsx",sheetName=paste0(tier,"All"),append=T)
    i<-i+1
    
  }
  
}


#START OF WEEK 5: Random 8
{
  roster<-read.csv("roster2031week4.csv")
  teams<-read.csv("allteamsweek4.csv")
  
  load("results.all")

  resultstotal<-results%>%
    group_by(Team)%>%
    summarize(Points=sum(Points))
  
  #Get Tier 1 Week 5 team lists
  team.list<-teams%>%
    filter(Level=="Tier 1")%>%
    select(Team,Score)%>%
    mutate(Rand=runif(32))%>%
    arrange(desc(Rand))%>%
    mutate(Tourney=rep(1:4,each=8))%>%
    select(-Rand)%>%
    left_join(resultstotal)%>%
    arrange(Tourney,desc(Points),desc(Score))%>%
    select(Team)%>%
    pull()%>%
    as.character()
  
  for(i in 1:4){
    assign(paste0("team.list",i),team.list[(8*(i-1)+1):(8*i)])
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier1Week5",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  #Get Tier 2 Week 5 team lists
  team.list<-teams%>%
    filter(Level=="Tier 2")%>%
    select(Team,Score)%>%
    mutate(Rand=runif(32))%>%
    arrange(desc(Rand))%>%
    mutate(Tourney=rep(1:4,each=8))%>%
    select(-Rand)%>%
    left_join(resultstotal)%>%
    arrange(Tourney,desc(Points),desc(Score))%>%
    select(Team)%>%
    pull()%>%
    as.character()
  
  for(i in 1:4){
    assign(paste0("team.list",i),team.list[(8*(i-1)+1):(8*i)])
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier2Week5",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  #Get Tier 3 Week 5 team lists
  team.list<-teams%>%
    filter(Level=="Tier 3")%>%
    select(Team,Score)%>%
    mutate(Rand=runif(32))%>%
    arrange(desc(Rand))%>%
    mutate(Tourney=rep(1:4,each=8))%>%
    select(-Rand)%>%
    left_join(resultstotal)%>%
    arrange(Tourney,desc(Points),desc(Score))%>%
    select(Team)%>%
    pull()%>%
    as.character()
  
  for(i in 1:4){
    assign(paste0("team.list",i),team.list[(8*(i-1)+1):(8*i)])
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier3Week5",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  #Get Tier 4 Week 4 team lists
  team.list<-teams%>%
    filter(Level=="Tier 4")%>%
    select(Team,Score)%>%
    mutate(Rand=runif(32))%>%
    arrange(desc(Rand))%>%
    mutate(Tourney=rep(1:4,each=8))%>%
    select(-Rand)%>%
    left_join(resultstotal)%>%
    arrange(Tourney,desc(Points),desc(Score))%>%
    select(Team)%>%
    pull()%>%
    as.character()
  
  for(i in 1:4){
    assign(paste0("team.list",i),team.list[(8*(i-1)+1):(8*i)])
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier4Week5",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  
  
  
  
  boxscore1<-update.wl.and.save(5,1)
  
  
  boxscore2<-update.wl.and.save(5,2)
  
  
  boxscore3<-update.wl.and.save(5,3)
  
  
  boxscore4<-update.wl.and.save(5,4)
  
  
  boxscore.all<-rbind(boxscore1,boxscore2,boxscore3,boxscore4)
  
  
  week.stats<-roster%>%
    left_join(boxscore.all)%>%
    mutate(Week=5)%>%
    select(1,2,21,3:7,9:20)%>%
    mutate(PerfAim=(Hits+Blocked+Caught)/Throws,
           PerfThrow=1-(Blocked+2*Caught)/(Hits+Blocked+Caught),
           PerfSpeed=Dodges/Targeted,
           PerfHands=(Blocks+2*Catches)/(HitA+Blocks+Catches),
           PerfOff=PerfAim+PerfThrow,
           PerfDef=PerfSpeed+PerfHands,
           PerfTotal=PerfOff+PerfDef)
  
  
  #for first week
  #write.csv(week.stats,"SeasonStats.csv",row.names=F)
  
  #for subsequent weeks
  season.stats<-read.csv("SeasonStats.csv")
  
  write.csv(rbind(season.stats,week.stats),"SeasonStats.csv",row.names=F)
  
  ## Here I have updated the rosters based on the week's performance
  ## the label "week1" denotes ratings AFTER week 1
  
  roster.new<-update.roster(roster,boxscore.all)
  
  write.csv(roster.new,"roster2031week5.csv",row.names=F)
  
  teams.new<-update.teams(teams,roster.new)
  
  write.csv(teams.new,"allteamsweek5.csv",row.names=F)
  
  update.results(wk=5)
  
  ##Already done for week 1
  tmp<-get.pow(boxscore.all,1,5)
  write.xlsx(tmp,"powweek5.xlsx",sheetName="Tier 1",append=F)
  tmp<-get.pow(boxscore.all,2,5)
  write.xlsx(tmp,"powweek5.xlsx",sheetName="Tier 2",append=T)
  tmp<-get.pow(boxscore.all,3,5)
  write.xlsx(tmp,"powweek5.xlsx",sheetName="Tier 3",append=T)
  tmp<-get.pow(boxscore.all,4,5)
  write.xlsx(tmp,"powweek5.xlsx",sheetName="Tier 4",append=T)
  
  
  tmp<-get.pow.running(1)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 1",append=F)
  tmp<-get.pow.running(2)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 2",append=T)
  tmp<-get.pow.running(3)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 3",append=T)
  tmp<-get.pow.running(4)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 4",append=T)
  
  load("results.all")
  
  standings<-results%>%
    mutate(Week=paste("W",Week,sep=""))%>%
    left_join(teams)%>%
    select(1,2,7,9,3,4)%>%
    spread(Week,Points)%>%
    mutate(Score=round(Score,1))%>%
    mutate(Total=W1+W2+W3+W4+W5)%>%
    arrange(Tier,Division,desc(Total))%>%
    left_join({
      results%>%
        group_by(Team)%>%
        summarize(Wins=sum(Wins))
    })%>%
    select(1:4,ncol(.),5:(ncol(.)-1))
  
    
  #Write the standings into something more readable  
  write.csv(standings,"standings.csv",row.names=F)
  
  tiers<-c("Tier 1","Tier 2","Tier 3","Tier 4")
  divs<-c("West","South","Midwest","East")
  
  i<-1
  for(tier in tiers){
    tmp<-standings%>%
      filter(Tier==tier)
    tmp2<-rbind(tmp[1:8,],rep("",ncol(tmp)),tmp[9:16,],
                rep("",ncol(tmp)),tmp[17:24,],
                rep("",ncol(tmp)),tmp[25:32,])
    write.xlsx(tmp2,"Standings.xlsx",sheetName=tier,append=ifelse(i==1,F,T))
    
    tmp3<-tmp%>%
      arrange(desc(Total))%>%
      select(1,Total,3:ncol(tmp))
    write.xlsx(tmp3,"Standings.xlsx",sheetName=paste0(tier,"All"),append=T)
    i<-i+1
    
  }
  
}


#START OF WEEK 6: Division 8
{
  roster<-read.csv("roster2031week5.csv")
  teams<-read.csv("allteamsweek5.csv")
  
  load("results.all")
  
  resultstotal<-results%>%
    group_by(Team)%>%
    summarize(Points=sum(Points),
              Wins=sum(Wins))

  #Get Tier 1 Week 6 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 1",Division==divs[i])%>%
      select(Team,Score)%>%
      left_join(resultstotal)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier1Week6",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  #Get Tier 2 Week 6 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 2",Division==divs[i])%>%
      select(Team,Score)%>%
      left_join(resultstotal)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier2Week6",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  #Get Tier 3 Week 6 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 3",Division==divs[i])%>%
      select(Team,Score)%>%
      left_join(resultstotal)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier3Week6",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  #Get Tier 4 Week 6 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 4",Division==divs[i])%>%
      select(Team,Score)%>%
      left_join(resultstotal)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier4Week6",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  
  
  
  
  boxscore1<-update.wl.and.save(6,1)
  
  
  boxscore2<-update.wl.and.save(6,2)
  
  
  boxscore3<-update.wl.and.save(6,3)
  
  
  boxscore4<-update.wl.and.save(6,4)
  
  
  boxscore.all<-rbind(boxscore1,boxscore2,boxscore3,boxscore4)
  
  
  week.stats<-roster%>%
    left_join(boxscore.all)%>%
    mutate(Week=6)%>%
    select(1,2,21,3:7,9:20)%>%
    mutate(PerfAim=(Hits+Blocked+Caught)/Throws,
           PerfThrow=1-(Blocked+2*Caught)/(Hits+Blocked+Caught),
           PerfSpeed=Dodges/Targeted,
           PerfHands=(Blocks+2*Catches)/(HitA+Blocks+Catches),
           PerfOff=PerfAim+PerfThrow,
           PerfDef=PerfSpeed+PerfHands,
           PerfTotal=PerfOff+PerfDef)
  
  
  #for first week
  #write.csv(week.stats,"SeasonStats.csv",row.names=F)
  
  #for subsequent weeks
  season.stats<-read.csv("SeasonStats.csv")
  
  write.csv(rbind(season.stats,week.stats),"SeasonStats.csv",row.names=F)
  
  ## Here I have updated the rosters based on the week's performance
  ## the label "week1" denotes ratings AFTER week 1
  
  roster.new<-update.roster(roster,boxscore.all)
  
  write.csv(roster.new,"roster2031week6.csv",row.names=F)
  
  teams.new<-update.teams(teams,roster.new)
  
  write.csv(teams.new,"allteamsweek6.csv",row.names=F)
  
  update.results(wk=6)
  
  ##Already done for week 1
  tmp<-get.pow(boxscore.all,1,6)
  write.xlsx(tmp,"powweek6.xlsx",sheetName="Tier 1",append=F)
  tmp<-get.pow(boxscore.all,2,6)
  write.xlsx(tmp,"powweek6.xlsx",sheetName="Tier 2",append=T)
  tmp<-get.pow(boxscore.all,3,6)
  write.xlsx(tmp,"powweek6.xlsx",sheetName="Tier 3",append=T)
  tmp<-get.pow(boxscore.all,4,6)
  write.xlsx(tmp,"powweek6.xlsx",sheetName="Tier 4",append=T)
  
  
  tmp<-get.pow.running(1)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 1",append=F)
  tmp<-get.pow.running(2)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 2",append=T)
  tmp<-get.pow.running(3)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 3",append=T)
  tmp<-get.pow.running(4)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 4",append=T)
  
  load("results.all")
  
  standings<-results%>%
    mutate(Week=paste("W",Week,sep=""))%>%
    left_join(teams)%>%
    select(1,2,7,9,3,4)%>%
    spread(Week,Points)%>%
    mutate(Score=round(Score,1))%>%
    mutate(Total=W1+W2+W3+W4+W5+W6)%>%
    arrange(Tier,Division,desc(Total))%>%
    left_join({
      results%>%
        group_by(Team)%>%
        summarize(Wins=sum(Wins))
    })%>%
    select(1:4,ncol(.),5:(ncol(.)-1))
  
  
  #Write the standings into something more readable  
  write.csv(standings,"standings.csv",row.names=F)
  
  tiers<-c("Tier 1","Tier 2","Tier 3","Tier 4")
  divs<-c("West","South","Midwest","East")
  
  i<-1
  for(tier in tiers){
    tmp<-standings%>%
      filter(Tier==tier)
    tmp2<-rbind(tmp[1:8,],rep("",ncol(tmp)),tmp[9:16,],
                rep("",ncol(tmp)),tmp[17:24,],
                rep("",ncol(tmp)),tmp[25:32,])
    write.xlsx(tmp2,"Standings.xlsx",sheetName=tier,append=ifelse(i==1,F,T))
    
    tmp3<-tmp%>%
      arrange(desc(Total))%>%
      select(1,Total,3:ncol(tmp))
    write.xlsx(tmp3,"Standings.xlsx",sheetName=paste0(tier,"All"),append=T)
    i<-i+1
    
  }
  
}


#START OF WEEK 7: Points 4
{
  roster<-read.csv("roster2031week6.csv")
  teams<-read.csv("allteamsweek6.csv")
  
  load("results.all")
  
  
  resultstotal<-results%>%
    group_by(Team)%>%
    summarize(Points=sum(Points),
              Wins=sum(Wins))
  
  #Get Tier 1 Week 7 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:8){
    team.list<-teams%>%
      filter(Level=="Tier 1")%>%
      select(Team,Division,Score)%>%
      left_join(resultstotal)%>%
      arrange(Division,desc(Points),desc(Wins),desc(Score))%>%
      group_by(Division)%>%
      slice(i)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:8) assign(paste("tourney",i,sep=""),run.tourney4(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d","e","f","g","h")
  for(i in 1:8) save(list=paste("tourney",i,sep=""),file=paste("Tier1Week7",ltrs[i],sep=""))
  
  show.tourney4(tourney8)
  
  
  #Get Tier 2 Week 7 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:8){
    team.list<-teams%>%
      filter(Level=="Tier 2")%>%
      select(Team,Division,Score)%>%
      left_join(resultstotal)%>%
      arrange(Division,desc(Points),desc(Wins),desc(Score))%>%
      group_by(Division)%>%
      slice(i)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:8) assign(paste("tourney",i,sep=""),run.tourney4(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d","e","f","g","h")
  for(i in 1:8) save(list=paste("tourney",i,sep=""),file=paste("Tier2Week7",ltrs[i],sep=""))
  
  show.tourney4(tourney8)
  
  
  #Get Tier 3 Week 7 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:8){
    team.list<-teams%>%
      filter(Level=="Tier 3")%>%
      select(Team,Division,Score)%>%
      left_join(resultstotal)%>%
      arrange(Division,desc(Points),desc(Wins),desc(Score))%>%
      group_by(Division)%>%
      slice(i)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:8) assign(paste("tourney",i,sep=""),run.tourney4(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d","e","f","g","h")
  for(i in 1:8) save(list=paste("tourney",i,sep=""),file=paste("Tier3Week7",ltrs[i],sep=""))
  
  show.tourney4(tourney8)
  
  
  #Get Tier 4 Week 7 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:8){
    team.list<-teams%>%
      filter(Level=="Tier 4")%>%
      select(Team,Division,Score)%>%
      left_join(resultstotal)%>%
      arrange(Division,desc(Points),desc(Wins),desc(Score))%>%
      group_by(Division)%>%
      slice(i)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:8) assign(paste("tourney",i,sep=""),run.tourney4(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d","e","f","g","h")
  for(i in 1:8) save(list=paste("tourney",i,sep=""),file=paste("Tier4Week7",ltrs[i],sep=""))
  
  show.tourney4(tourney1)
  
  
  
  
  
  boxscore1<-update.wl.and.save(7,1)
  
  
  boxscore2<-update.wl.and.save(7,2)
  
  
  boxscore3<-update.wl.and.save(7,3)
  
  
  boxscore4<-update.wl.and.save(7,4)
  
  
  boxscore.all<-rbind(boxscore1,boxscore2,boxscore3,boxscore4)
  
  
  week.stats<-roster%>%
    left_join(boxscore.all)%>%
    mutate(Week=7)%>%
    select(1,2,21,3:7,9:20)%>%
    mutate(PerfAim=(Hits+Blocked+Caught)/Throws,
           PerfThrow=1-(Blocked+2*Caught)/(Hits+Blocked+Caught),
           PerfSpeed=Dodges/Targeted,
           PerfHands=(Blocks+2*Catches)/(HitA+Blocks+Catches),
           PerfOff=PerfAim+PerfThrow,
           PerfDef=PerfSpeed+PerfHands,
           PerfTotal=PerfOff+PerfDef)
  
  
  #for first week
  #write.csv(week.stats,"SeasonStats.csv",row.names=F)
  
  #for subsequent weeks
  season.stats<-read.csv("SeasonStats.csv")
  
  write.csv(rbind(season.stats,week.stats),"SeasonStats.csv",row.names=F)
  
  ## Here I have updated the rosters based on the week's performance
  ## the label "week1" denotes ratings AFTER week 1
  
  roster.new<-update.roster(roster,boxscore.all)
  
  write.csv(roster.new,"roster2031week7.csv",row.names=F)
  
  teams.new<-update.teams(teams,roster.new)
  
  write.csv(teams.new,"allteamsweek7.csv",row.names=F)
  
  update.results(wk=7)
  
  ##Already done for week 1
  tmp<-get.pow(boxscore.all,1,7)
  write.xlsx(tmp,"powweek7.xlsx",sheetName="Tier 1",append=F)
  tmp<-get.pow(boxscore.all,2,7)
  write.xlsx(tmp,"powweek7.xlsx",sheetName="Tier 2",append=T)
  tmp<-get.pow(boxscore.all,3,7)
  write.xlsx(tmp,"powweek7.xlsx",sheetName="Tier 3",append=T)
  tmp<-get.pow(boxscore.all,4,7)
  write.xlsx(tmp,"powweek7.xlsx",sheetName="Tier 4",append=T)
  
  
  tmp<-get.pow.running(1)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 1",append=F)
  tmp<-get.pow.running(2)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 2",append=T)
  tmp<-get.pow.running(3)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 3",append=T)
  tmp<-get.pow.running(4)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 4",append=T)
  
  load("results.all")
  
  standings<-results%>%
    mutate(Week=paste("W",Week,sep=""))%>%
    left_join(teams)%>%
    select(1,2,7,9,3,4)%>%
    spread(Week,Points)%>%
    mutate(Score=round(Score,1))%>%
    mutate(Total=W1+W2+W3+W4+W5+W6+W7)%>%
    arrange(Tier,Division,desc(Total))%>%
    left_join({
      results%>%
        group_by(Team)%>%
        summarize(Wins=sum(Wins))
    })%>%
    select(1:4,ncol(.),5:(ncol(.)-1))
  
  #Write the standings into something more readable  
  write.csv(standings,"standings.csv",row.names=F)
  
  tiers<-c("Tier 1","Tier 2","Tier 3","Tier 4")
  divs<-c("West","South","Midwest","East")
  
  i<-1
  for(tier in tiers){
    tmp<-standings%>%
      filter(Tier==tier)
    tmp2<-rbind(tmp[1:8,],rep("",ncol(tmp)),tmp[9:16,],
                rep("",ncol(tmp)),tmp[17:24,],
                rep("",ncol(tmp)),tmp[25:32,])
    write.xlsx(tmp2,"Standings.xlsx",sheetName=tier,append=ifelse(i==1,F,T))
    
    tmp3<-tmp%>%
      arrange(desc(Total))%>%
      select(1,Total,3:ncol(tmp))
    write.xlsx(tmp3,"Standings.xlsx",sheetName=paste0(tier,"All"),append=T)
    i<-i+1
  }
  
}


#START OF WEEK 8: Division 8
{
  roster<-read.csv("roster2031week7.csv")
  teams<-read.csv("allteamsweek7.csv")
  
  load("results.all")
  
  resultstotal<-results%>%
    group_by(Team)%>%
    summarize(Points=sum(Points),
              Wins=sum(Wins))
  
  #Get Tier 1 Week 8 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 1",Division==divs[i])%>%
      select(Team,Score)%>%
      left_join(resultstotal)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier1Week8",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  #Get Tier 2 Week 8 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 2",Division==divs[i])%>%
      select(Team,Score)%>%
      left_join(resultstotal)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier2Week8",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  #Get Tier 3 Week 8 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 3",Division==divs[i])%>%
      select(Team,Score)%>%
      left_join(resultstotal)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier3Week8",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  #Get Tier 4 Week 8 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 4",Division==divs[i])%>%
      select(Team,Score)%>%
      left_join(resultstotal)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier4Week8",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  
  
  
  
  boxscore1<-update.wl.and.save(8,1)
  
  
  boxscore2<-update.wl.and.save(8,2)
  
  
  boxscore3<-update.wl.and.save(8,3)
  
  
  boxscore4<-update.wl.and.save(8,4)
  
  
  boxscore.all<-rbind(boxscore1,boxscore2,boxscore3,boxscore4)
  
  
  week.stats<-roster%>%
    left_join(boxscore.all)%>%
    mutate(Week=8)%>%
    select(1,2,21,3:7,9:20)%>%
    mutate(PerfAim=(Hits+Blocked+Caught)/Throws,
           PerfThrow=1-(Blocked+2*Caught)/(Hits+Blocked+Caught),
           PerfSpeed=Dodges/Targeted,
           PerfHands=(Blocks+2*Catches)/(HitA+Blocks+Catches),
           PerfOff=PerfAim+PerfThrow,
           PerfDef=PerfSpeed+PerfHands,
           PerfTotal=PerfOff+PerfDef)
  
  
  #for first week
  #write.csv(week.stats,"SeasonStats.csv",row.names=F)
  
  #for subsequent weeks
  season.stats<-read.csv("SeasonStats.csv")
  
  write.csv(rbind(season.stats,week.stats),"SeasonStats.csv",row.names=F)
  
  ## Here I have updated the rosters based on the week's performance
  ## the label "week1" denotes ratings AFTER week 1
  
  roster.new<-update.roster(roster,boxscore.all)
  
  write.csv(roster.new,"roster2031week8.csv",row.names=F)
  
  teams.new<-update.teams(teams,roster.new)
  
  write.csv(teams.new,"allteamsweek8.csv",row.names=F)
  
  update.results(wk=8)
  
  ##Already done for week 1
  tmp<-get.pow(boxscore.all,1,8)
  write.xlsx(tmp,"powweek8.xlsx",sheetName="Tier 1",append=F)
  tmp<-get.pow(boxscore.all,2,8)
  write.xlsx(tmp,"powweek8.xlsx",sheetName="Tier 2",append=T)
  tmp<-get.pow(boxscore.all,3,8)
  write.xlsx(tmp,"powweek8.xlsx",sheetName="Tier 3",append=T)
  tmp<-get.pow(boxscore.all,4,8)
  write.xlsx(tmp,"powweek8.xlsx",sheetName="Tier 4",append=T)
  
  
  tmp<-get.pow.running(1)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 1",append=F)
  tmp<-get.pow.running(2)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 2",append=T)
  tmp<-get.pow.running(3)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 3",append=T)
  tmp<-get.pow.running(4)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 4",append=T)
  
  load("results.all")
  
  standings<-results%>%
    mutate(Week=paste("W",Week,sep=""))%>%
    left_join(teams.new)%>%
    select(1,2,7,9,3,4)%>%
    spread(Week,Points)%>%
    mutate(Score=round(Score,1))%>%
    mutate(Total=W1+W2+W3+W4+W5+W6+W7+W8)%>%
    arrange(Tier,Division,desc(Total))%>%
    left_join({
      results%>%
        group_by(Team)%>%
        summarize(Wins=sum(Wins))
    })%>%
    arrange(Tier,Division,desc(Total),desc(Wins),desc(Score))%>%
    select(1:4,ncol(.),5:(ncol(.)-1))
  
  
  #Write the standings into something more readable  
  write.csv(standings,"standings.csv",row.names=F)
  
  tiers<-c("Tier 1","Tier 2","Tier 3","Tier 4")
  divs<-c("West","South","Midwest","East")
  
  i<-1
  for(tier in tiers){
    tmp<-standings%>%
      filter(Tier==tier)
    tmp2<-rbind(tmp[1:8,],rep("",ncol(tmp)),tmp[9:16,],
                rep("",ncol(tmp)),tmp[17:24,],
                rep("",ncol(tmp)),tmp[25:32,])
    write.xlsx(tmp2,"Standings.xlsx",sheetName=tier,append=ifelse(i==1,F,T))
    
    tmp3<-tmp%>%
      arrange(desc(Total),desc(Wins),desc(Score))%>%
      select(1,Total,3:ncol(tmp))
    write.xlsx(tmp3,"Standings.xlsx",sheetName=paste0(tier,"All"),append=T)
    i<-i+1
    
  }
  
}


#START OF WEEK 9: Division 8
{
  roster<-read.csv("roster2031week8.csv")
  teams<-read.csv("allteamsweek8.csv")
  
  load("results.all")
  
  resultstotal<-results%>%
    group_by(Team)%>%
    summarize(Points=sum(Points),
              Wins=sum(Wins))
  
  #Get Tier 1 Week 9 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 1",Division==divs[i])%>%
      select(Team,Score)%>%
      left_join(resultstotal)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier1Week9",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  #Get Tier 2 Week 9 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 2",Division==divs[i])%>%
      select(Team,Score)%>%
      left_join(resultstotal)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier2Week9",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  #Get Tier 3 Week 9 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 3",Division==divs[i])%>%
      select(Team,Score)%>%
      left_join(resultstotal)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier3Week9",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  #Get Tier 4 Week 9 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 4",Division==divs[i])%>%
      select(Team,Score)%>%
      left_join(resultstotal)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier4Week9",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  
  
  
  
  boxscore1<-update.wl.and.save(9,1)
  
  
  boxscore2<-update.wl.and.save(9,2)
  
  
  boxscore3<-update.wl.and.save(9,3)
  
  
  boxscore4<-update.wl.and.save(9,4)
  
  
  boxscore.all<-rbind(boxscore1,boxscore2,boxscore3,boxscore4)
  
  
  week.stats<-roster%>%
    left_join(boxscore.all)%>%
    mutate(Week=9)%>%
    select(1,2,21,3:7,9:20)%>%
    mutate(PerfAim=(Hits+Blocked+Caught)/Throws,
           PerfThrow=1-(Blocked+2*Caught)/(Hits+Blocked+Caught),
           PerfSpeed=Dodges/Targeted,
           PerfHands=(Blocks+2*Catches)/(HitA+Blocks+Catches),
           PerfOff=PerfAim+PerfThrow,
           PerfDef=PerfSpeed+PerfHands,
           PerfTotal=PerfOff+PerfDef)
  
  
  #for first week
  #write.csv(week.stats,"SeasonStats.csv",row.names=F)
  
  #for subsequent weeks
  season.stats<-read.csv("SeasonStats.csv")
  
  write.csv(rbind(season.stats,week.stats),"SeasonStats.csv",row.names=F)
  
  ## Here I have updated the rosters based on the week's performance
  ## the label "week1" denotes ratings AFTER week 1
  
  roster.new<-update.roster(roster,boxscore.all)
  
  write.csv(roster.new,"roster2031week9.csv",row.names=F)
  
  teams.new<-update.teams(teams,roster.new)
  
  write.csv(teams.new,"allteamsweek9.csv",row.names=F)
  
  update.results(wk=9)
  
  ##Already done for week 1
  tmp<-get.pow(boxscore.all,1,9)
  write.xlsx(tmp,"powweek9.xlsx",sheetName="Tier 1",append=F)
  tmp<-get.pow(boxscore.all,2,9)
  write.xlsx(tmp,"powweek9.xlsx",sheetName="Tier 2",append=T)
  tmp<-get.pow(boxscore.all,3,9)
  write.xlsx(tmp,"powweek9.xlsx",sheetName="Tier 3",append=T)
  tmp<-get.pow(boxscore.all,4,9)
  write.xlsx(tmp,"powweek9.xlsx",sheetName="Tier 4",append=T)
  
  
  tmp<-get.pow.running(1)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 1",append=F)
  tmp<-get.pow.running(2)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 2",append=T)
  tmp<-get.pow.running(3)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 3",append=T)
  tmp<-get.pow.running(4)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 4",append=T)
  
  load("results.all")
  
  standings<-results%>%
    mutate(Week=paste("W",Week,sep=""))%>%
    left_join(teams.new)%>%
    select(1,2,7,9,3,4)%>%
    spread(Week,Points)%>%
    mutate(Score=round(Score,1))%>%
    mutate(Total=W1+W2+W3+W4+W5+W6+W7+W8+W9)%>%
    arrange(Tier,Division,desc(Total))%>%
    left_join({
      results%>%
        group_by(Team)%>%
        summarize(Wins=sum(Wins))
    })%>%
    arrange(Tier,Division,desc(Total),desc(Wins),desc(Score))%>%
    select(1:4,ncol(.),5:(ncol(.)-1))
  
  
  #Write the standings into something more readable  
  write.csv(standings,"standings.csv",row.names=F)
  
  tiers<-c("Tier 1","Tier 2","Tier 3","Tier 4")
  divs<-c("West","South","Midwest","East")
  
  i<-1
  for(tier in tiers){
    tmp<-standings%>%
      filter(Tier==tier)
    tmp2<-rbind(tmp[1:8,],rep("",ncol(tmp)),tmp[9:16,],
                rep("",ncol(tmp)),tmp[17:24,],
                rep("",ncol(tmp)),tmp[25:32,])
    write.xlsx(tmp2,"Standings.xlsx",sheetName=tier,append=ifelse(i==1,F,T))
    
    tmp3<-tmp%>%
      arrange(desc(Total),desc(Wins),desc(Score))%>%
      select(1,Total,3:ncol(tmp))
    write.xlsx(tmp3,"Standings.xlsx",sheetName=paste0(tier,"All"),append=T)
    i<-i+1
    
  }
  
}


#START OF WEEK 10: Points 8
{
  roster<-read.csv("roster2031week9.csv")
  teams<-read.csv("allteamsweek9.csv")
  
  load("results.all")
  
  resultstotal<-results%>%
    group_by(Team)%>%
    summarize(Points=sum(Points),
              Wins=sum(Wins))
  
  #Get Tier 1 Week 10 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 1")%>%
      select(Team,Division,Score)%>%
      left_join(resultstotal)%>%
      arrange(Division,desc(Points),desc(Wins),desc(Score))%>%
      group_by(Division)%>%
      slice((2*i-1):(2*i))%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier1Week10",ltrs[i],sep=""))
  
  show.tourney(tourney4)
  
  
  #Get Tier 2 Week 10 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 2")%>%
      select(Team,Division,Score)%>%
      left_join(resultstotal)%>%
      arrange(Division,desc(Points),desc(Wins),desc(Score))%>%
      group_by(Division)%>%
      slice((2*i-1):(2*i))%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier2Week10",ltrs[i],sep=""))
  
  show.tourney(tourney4)
  
  
  #Get Tier 3 Week 10 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 3")%>%
      select(Team,Division,Score)%>%
      left_join(resultstotal)%>%
      arrange(Division,desc(Points),desc(Wins),desc(Score))%>%
      group_by(Division)%>%
      slice((2*i-1):(2*i))%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier3Week10",ltrs[i],sep=""))
  
  show.tourney(tourney4)
  
  
  #Get Tier 4 Week 10 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 4")%>%
      select(Team,Division,Score)%>%
      left_join(resultstotal)%>%
      arrange(Division,desc(Points),desc(Wins),desc(Score))%>%
      group_by(Division)%>%
      slice((2*i-1):(2*i))%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier4Week10",ltrs[i],sep=""))
  
  show.tourney(tourney4)
  
  
  
  
  
  
  boxscore1<-update.wl.and.save(10,1)
  
  
  boxscore2<-update.wl.and.save(10,2)
  
  
  boxscore3<-update.wl.and.save(10,3)
  
  
  boxscore4<-update.wl.and.save(10,4)
  
  
  boxscore.all<-rbind(boxscore1,boxscore2,boxscore3,boxscore4)
  
  
  week.stats<-roster%>%
    left_join(boxscore.all)%>%
    mutate(Week=10)%>%
    select(1,2,21,3:7,9:20)%>%
    mutate(PerfAim=(Hits+Blocked+Caught)/Throws,
           PerfThrow=1-(Blocked+2*Caught)/(Hits+Blocked+Caught),
           PerfSpeed=Dodges/Targeted,
           PerfHands=(Blocks+2*Catches)/(HitA+Blocks+Catches),
           PerfOff=PerfAim+PerfThrow,
           PerfDef=PerfSpeed+PerfHands,
           PerfTotal=PerfOff+PerfDef)
  
  
  #for first week
  #write.csv(week.stats,"SeasonStats.csv",row.names=F)
  
  #for subsequent weeks
  season.stats<-read.csv("SeasonStats.csv")
  
  write.csv(rbind(season.stats,week.stats),"SeasonStats.csv",row.names=F)
  
  ## Here I have updated the rosters based on the week's performance
  ## the label "week1" denotes ratings AFTER week 1
  
  roster.new<-update.roster(roster,boxscore.all)
  
  write.csv(roster.new,"roster2031week10.csv",row.names=F)
  
  teams.new<-update.teams(teams,roster.new)
  
  write.csv(teams.new,"allteamsweek10.csv",row.names=F)
  
  update.results(wk=10)
  
  ##Already done for week 1
  tmp<-get.pow(boxscore.all,1,10)
  write.xlsx(tmp,"powweek10.xlsx",sheetName="Tier 1",append=F)
  tmp<-get.pow(boxscore.all,2,10)
  write.xlsx(tmp,"powweek10.xlsx",sheetName="Tier 2",append=T)
  tmp<-get.pow(boxscore.all,3,10)
  write.xlsx(tmp,"powweek10.xlsx",sheetName="Tier 3",append=T)
  tmp<-get.pow(boxscore.all,4,10)
  write.xlsx(tmp,"powweek10.xlsx",sheetName="Tier 4",append=T)
  
  
  tmp<-get.pow.running(1)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 1",append=F)
  tmp<-get.pow.running(2)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 2",append=T)
  tmp<-get.pow.running(3)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 3",append=T)
  tmp<-get.pow.running(4)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 4",append=T)
  
  load("results.all")
  
  standings<-results%>%
    mutate(Week=ifelse(Week>=10,paste0("W",Week),paste0("W0",Week)))%>%
    left_join(teams.new)%>%
    select(1,2,7,9,3,4)%>%
    spread(Week,Points)%>%
    mutate(Score=round(Score,1))%>%
    mutate(Total=W01+W02+W03+W04+W05+W06+W07+W08+W09+W10)%>%
    arrange(Tier,Division,desc(Total))%>%
    left_join({
      results%>%
        group_by(Team)%>%
        summarize(Wins=sum(Wins))
    })%>%
    arrange(Tier,Division,desc(Total),desc(Wins),desc(Score))%>%
    select(1:4,ncol(.),5:(ncol(.)-1))
  
  
  #Write the standings into something more readable  
  write.csv(standings,"standings.csv",row.names=F)
  
  tiers<-c("Tier 1","Tier 2","Tier 3","Tier 4")
  divs<-c("West","South","Midwest","East")
  
  i<-1
  for(tier in tiers){
    tmp<-standings%>%
      filter(Tier==tier)
    tmp2<-rbind(tmp[1:8,],rep("",ncol(tmp)),tmp[9:16,],
                rep("",ncol(tmp)),tmp[17:24,],
                rep("",ncol(tmp)),tmp[25:32,])
    write.xlsx(tmp2,"Standings.xlsx",sheetName=tier,append=ifelse(i==1,F,T))
    
    tmp3<-tmp%>%
      arrange(desc(Total),desc(Wins),desc(Score))%>%
      select(1,Total,3:ncol(tmp))
    write.xlsx(tmp3,"Standings.xlsx",sheetName=paste0(tier,"All"),append=T)
    i<-i+1
    
  }
  
}


#START OF WEEK 11: Division 4
{
  roster<-read.csv("roster2031week10.csv")
  teams<-read.csv("allteamsweek10.csv")
  
  load("results.all")
  
  
  resultstotal<-results%>%
    group_by(Team)%>%
    summarize(Points=sum(Points),
              Wins=sum(Wins))
  
  #Get Tier 1 Week 11 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:8){
    team.list<-teams%>%
      filter(Level=="Tier 1",Division==divs[ceiling(i/2)])%>%
      select(Team,Division,Score)%>%
      left_join(resultstotal)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      slice(c(1,3,5,7)+((i+1)%%2))%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:8) assign(paste("tourney",i,sep=""),run.tourney4(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d","e","f","g","h")
  for(i in 1:8) save(list=paste("tourney",i,sep=""),file=paste("Tier1Week11",ltrs[i],sep=""))
  
  show.tourney4(tourney1)
  
  
  #Get Tier 2 Week 11 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:8){
    team.list<-teams%>%
      filter(Level=="Tier 2",Division==divs[ceiling(i/2)])%>%
      select(Team,Division,Score)%>%
      left_join(resultstotal)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      slice(c(1,3,5,7)+((i+1)%%2))%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:8) assign(paste("tourney",i,sep=""),run.tourney4(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d","e","f","g","h")
  for(i in 1:8) save(list=paste("tourney",i,sep=""),file=paste("Tier2Week11",ltrs[i],sep=""))
  
  show.tourney4(tourney1)
  
  
  #Get Tier 3 Week 11 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:8){
    team.list<-teams%>%
      filter(Level=="Tier 3",Division==divs[ceiling(i/2)])%>%
      select(Team,Division,Score)%>%
      left_join(resultstotal)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      slice(c(1,3,5,7)+((i+1)%%2))%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:8) assign(paste("tourney",i,sep=""),run.tourney4(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d","e","f","g","h")
  for(i in 1:8) save(list=paste("tourney",i,sep=""),file=paste("Tier3Week11",ltrs[i],sep=""))
  
  show.tourney4(tourney1)
  
  
  #Get Tier 4 Week 11 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:8){
    team.list<-teams%>%
      filter(Level=="Tier 4",Division==divs[ceiling(i/2)])%>%
      select(Team,Division,Score)%>%
      left_join(resultstotal)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      slice(c(1,3,5,7)+((i+1)%%2))%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:8) assign(paste("tourney",i,sep=""),run.tourney4(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d","e","f","g","h")
  for(i in 1:8) save(list=paste("tourney",i,sep=""),file=paste("Tier4Week11",ltrs[i],sep=""))
  
  show.tourney4(tourney1)
  
  
  
  
  
  boxscore1<-update.wl.and.save(11,1)
  
  
  boxscore2<-update.wl.and.save(11,2)
  
  
  boxscore3<-update.wl.and.save(11,3)
  
  
  boxscore4<-update.wl.and.save(11,4)
  
  
  boxscore.all<-rbind(boxscore1,boxscore2,boxscore3,boxscore4)
  
  
  week.stats<-roster%>%
    left_join(boxscore.all)%>%
    mutate(Week=11)%>%
    select(1,2,21,3:7,9:20)%>%
    mutate(PerfAim=(Hits+Blocked+Caught)/Throws,
           PerfThrow=1-(Blocked+2*Caught)/(Hits+Blocked+Caught),
           PerfSpeed=Dodges/Targeted,
           PerfHands=(Blocks+2*Catches)/(HitA+Blocks+Catches),
           PerfOff=PerfAim+PerfThrow,
           PerfDef=PerfSpeed+PerfHands,
           PerfTotal=PerfOff+PerfDef)
  
  
  #for first week
  #write.csv(week.stats,"SeasonStats.csv",row.names=F)
  
  #for subsequent weeks
  season.stats<-read.csv("SeasonStats.csv")
  
  write.csv(rbind(season.stats,week.stats),"SeasonStats.csv",row.names=F)
  
  ## Here I have updated the rosters based on the week's performance
  ## the label "week1" denotes ratings AFTER week 1
  
  roster.new<-update.roster(roster,boxscore.all)
  
  write.csv(roster.new,"roster2031week11.csv",row.names=F)
  
  teams.new<-update.teams(teams,roster.new)
  
  write.csv(teams.new,"allteamsweek11.csv",row.names=F)
  
  update.results(wk=11)
  
  ##Already done for week 1
  tmp<-get.pow(boxscore.all,1,11)
  write.xlsx(tmp,"powweek11.xlsx",sheetName="Tier 1",append=F)
  tmp<-get.pow(boxscore.all,2,11)
  write.xlsx(tmp,"powweek11.xlsx",sheetName="Tier 2",append=T)
  tmp<-get.pow(boxscore.all,3,11)
  write.xlsx(tmp,"powweek11.xlsx",sheetName="Tier 3",append=T)
  tmp<-get.pow(boxscore.all,4,11)
  write.xlsx(tmp,"powweek11.xlsx",sheetName="Tier 4",append=T)
  
  
  tmp<-get.pow.running(1)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 1",append=F)
  tmp<-get.pow.running(2)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 2",append=T)
  tmp<-get.pow.running(3)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 3",append=T)
  tmp<-get.pow.running(4)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 4",append=T)
  
  load("results.all")
  
  standings<-results%>%
    mutate(Week=ifelse(Week>=10,paste0("W",Week),paste0("W0",Week)))%>%
    left_join(teams)%>%
    select(1,2,7,9,3,4)%>%
    spread(Week,Points)%>%
    mutate(Score=round(Score,1))%>%
    mutate(Total=W01+W02+W03+W04+W05+W06+W07+W08+W09+W10+W11)%>%
    arrange(Tier,Division,desc(Total))%>%
    left_join({
      results%>%
        group_by(Team)%>%
        summarize(Wins=sum(Wins))
    })%>%
    select(1:4,ncol(.),5:(ncol(.)-1))
  
  #Write the standings into something more readable  
  write.csv(standings,"standings.csv",row.names=F)
  
  tiers<-c("Tier 1","Tier 2","Tier 3","Tier 4")
  divs<-c("West","South","Midwest","East")
  
  i<-1
  for(tier in tiers){
    tmp<-standings%>%
      filter(Tier==tier)
    tmp2<-rbind(tmp[1:8,],rep("",ncol(tmp)),tmp[9:16,],
                rep("",ncol(tmp)),tmp[17:24,],
                rep("",ncol(tmp)),tmp[25:32,])
    write.xlsx(tmp2,"Standings.xlsx",sheetName=tier,append=ifelse(i==1,F,T))
    
    tmp3<-tmp%>%
      arrange(desc(Total))%>%
      select(1,Total,3:ncol(tmp))
    write.xlsx(tmp3,"Standings.xlsx",sheetName=paste0(tier,"All"),append=T)
    i<-i+1
  }
  
}


#START OF WEEK 12: Division 8
{
  roster<-read.csv("roster2031week11.csv")
  teams<-read.csv("allteamsweek11.csv")
  
  load("results.all")
  
  resultstotal<-results%>%
    group_by(Team)%>%
    summarize(Points=sum(Points),
              Wins=sum(Wins))
  
  #Get Tier 1 Week 12 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 1",Division==divs[i])%>%
      select(Team,Score)%>%
      left_join(resultstotal)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier1Week12",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  #Get Tier 2 Week 12 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 2",Division==divs[i])%>%
      select(Team,Score)%>%
      left_join(resultstotal)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier2Week12",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  #Get Tier 3 Week 12 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 3",Division==divs[i])%>%
      select(Team,Score)%>%
      left_join(resultstotal)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier3Week12",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  #Get Tier 4 Week 12 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 4",Division==divs[i])%>%
      select(Team,Score)%>%
      left_join(resultstotal)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier4Week12",ltrs[i],sep=""))
  
  show.tourney(tourney4)
  
  
  
  
  
  
  boxscore1<-update.wl.and.save(12,1)
  
  
  boxscore2<-update.wl.and.save(12,2)
  
  
  boxscore3<-update.wl.and.save(12,3)
  
  
  boxscore4<-update.wl.and.save(12,4)
  
  
  boxscore.all<-rbind(boxscore1,boxscore2,boxscore3,boxscore4)
  
  
  week.stats<-roster%>%
    left_join(boxscore.all)%>%
    mutate(Week=12)%>%
    select(1,2,21,3:7,9:20)%>%
    mutate(PerfAim=(Hits+Blocked+Caught)/Throws,
           PerfThrow=1-(Blocked+2*Caught)/(Hits+Blocked+Caught),
           PerfSpeed=Dodges/Targeted,
           PerfHands=(Blocks+2*Catches)/(HitA+Blocks+Catches),
           PerfOff=PerfAim+PerfThrow,
           PerfDef=PerfSpeed+PerfHands,
           PerfTotal=PerfOff+PerfDef)
  
  
  #for first week
  #write.csv(week.stats,"SeasonStats.csv",row.names=F)
  
  #for subsequent weeks
  season.stats<-read.csv("SeasonStats.csv")
  
  write.csv(rbind(season.stats,week.stats),"SeasonStats.csv",row.names=F)
  
  ## Here I have updated the rosters based on the week's performance
  ## the label "week1" denotes ratings AFTER week 1
  
  roster.new<-update.roster(roster,boxscore.all)
  
  write.csv(roster.new,"roster2031week12.csv",row.names=F)
  
  teams.new<-update.teams(teams,roster.new)
  
  write.csv(teams.new,"allteamsweek12.csv",row.names=F)
  
  update.results(wk=12)
  
  ##Already done for week 1
  tmp<-get.pow(boxscore.all,1,12)
  write.xlsx(tmp,"powweek12.xlsx",sheetName="Tier 1",append=F)
  tmp<-get.pow(boxscore.all,2,12)
  write.xlsx(tmp,"powweek12.xlsx",sheetName="Tier 2",append=T)
  tmp<-get.pow(boxscore.all,3,12)
  write.xlsx(tmp,"powweek12.xlsx",sheetName="Tier 3",append=T)
  tmp<-get.pow(boxscore.all,4,12)
  write.xlsx(tmp,"powweek12.xlsx",sheetName="Tier 4",append=T)
  
  
  tmp<-get.pow.running(1)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 1",append=F)
  tmp<-get.pow.running(2)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 2",append=T)
  tmp<-get.pow.running(3)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 3",append=T)
  tmp<-get.pow.running(4)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 4",append=T)
  
  load("results.all")
  
  standings<-results%>%
    mutate(Week=ifelse(Week>=10,paste0("W",Week),paste0("W0",Week)))%>%
    left_join(teams)%>%
    select(1,2,7,9,3,4)%>%
    spread(Week,Points)%>%
    mutate(Score=round(Score,1))%>%
    mutate(Total=W01+W02+W03+W04+W05+W06+W07+W08+W09+W10+W11+W12)%>%
    arrange(Tier,Division,desc(Total))%>%
    left_join({
      results%>%
        group_by(Team)%>%
        summarize(Wins=sum(Wins))
    })%>%
    arrange(Tier,Division,desc(Total),desc(Wins),desc(Score))%>%
    select(1:4,ncol(.),5:(ncol(.)-1))
  
  
  #Write the standings into something more readable  
  write.csv(standings,"standings.csv",row.names=F)
  
  tiers<-c("Tier 1","Tier 2","Tier 3","Tier 4")
  divs<-c("West","South","Midwest","East")
  
  i<-1
  for(tier in tiers){
    tmp<-standings%>%
      filter(Tier==tier)
    tmp2<-rbind(tmp[1:8,],rep("",ncol(tmp)),tmp[9:16,],
                rep("",ncol(tmp)),tmp[17:24,],
                rep("",ncol(tmp)),tmp[25:32,])
    write.xlsx(tmp2,"Standings.xlsx",sheetName=tier,append=ifelse(i==1,F,T))
    
    tmp3<-tmp%>%
      arrange(desc(Total),desc(Wins),desc(Score))%>%
      select(1,Total,3:ncol(tmp))
    write.xlsx(tmp3,"Standings.xlsx",sheetName=paste0(tier,"All"),append=T)
    i<-i+1
    
  }
  
}


#START OF WEEK 13: Division 8
{
  roster<-read.csv("roster2031week12.csv")
  teams<-read.csv("allteamsweek12.csv")
  
  load("results.all")
  
  resultstotal<-results%>%
    group_by(Team)%>%
    summarize(Points=sum(Points),
              Wins=sum(Wins))
  
  #Get Tier 1 Week 13 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 1",Division==divs[i])%>%
      select(Team,Score)%>%
      left_join(resultstotal)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier1Week13",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  #Get Tier 2 Week 13 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 2",Division==divs[i])%>%
      select(Team,Score)%>%
      left_join(resultstotal)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier2Week13",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  #Get Tier 3 Week 13 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 3",Division==divs[i])%>%
      select(Team,Score)%>%
      left_join(resultstotal)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier3Week13",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  #Get Tier 4 Week 13 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 4",Division==divs[i])%>%
      select(Team,Score)%>%
      left_join(resultstotal)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier4Week13",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  
  
  
  
  boxscore1<-update.wl.and.save(13,1)
  
  
  boxscore2<-update.wl.and.save(13,2)
  
  
  boxscore3<-update.wl.and.save(13,3)
  
  
  boxscore4<-update.wl.and.save(13,4)
  
  
  boxscore.all<-rbind(boxscore1,boxscore2,boxscore3,boxscore4)
  
  
  week.stats<-roster%>%
    left_join(boxscore.all)%>%
    mutate(Week=13)%>%
    select(1,2,21,3:7,9:20)%>%
    mutate(PerfAim=(Hits+Blocked+Caught)/Throws,
           PerfThrow=1-(Blocked+2*Caught)/(Hits+Blocked+Caught),
           PerfSpeed=Dodges/Targeted,
           PerfHands=(Blocks+2*Catches)/(HitA+Blocks+Catches),
           PerfOff=PerfAim+PerfThrow,
           PerfDef=PerfSpeed+PerfHands,
           PerfTotal=PerfOff+PerfDef)
  
  
  #for first week
  #write.csv(week.stats,"SeasonStats.csv",row.names=F)
  
  #for subsequent weeks
  season.stats<-read.csv("SeasonStats.csv")
  
  write.csv(rbind(season.stats,week.stats),"SeasonStats.csv",row.names=F)
  
  ## Here I have updated the rosters based on the week's performance
  ## the label "week1" denotes ratings AFTER week 1
  
  roster.new<-update.roster(roster,boxscore.all)
  
  write.csv(roster.new,"roster2031week13.csv",row.names=F)
  
  teams.new<-update.teams(teams,roster.new)
  
  write.csv(teams.new,"allteamsweek13.csv",row.names=F)
  
  update.results(wk=13)
  
  ##Already done for week 1
  tmp<-get.pow(boxscore.all,1,13)
  write.xlsx(tmp,"powweek13.xlsx",sheetName="Tier 1",append=F)
  tmp<-get.pow(boxscore.all,2,13)
  write.xlsx(tmp,"powweek13.xlsx",sheetName="Tier 2",append=T)
  tmp<-get.pow(boxscore.all,3,13)
  write.xlsx(tmp,"powweek13.xlsx",sheetName="Tier 3",append=T)
  tmp<-get.pow(boxscore.all,4,13)
  write.xlsx(tmp,"powweek13.xlsx",sheetName="Tier 4",append=T)
  
  
  tmp<-get.pow.running(1)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 1",append=F)
  tmp<-get.pow.running(2)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 2",append=T)
  tmp<-get.pow.running(3)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 3",append=T)
  tmp<-get.pow.running(4)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 4",append=T)
  
  load("results.all")
  
  standings<-results%>%
    mutate(Week=ifelse(Week>=10,paste0("W",Week),paste0("W0",Week)))%>%
    left_join(teams)%>%
    select(1,2,7,9,3,4)%>%
    spread(Week,Points)%>%
    mutate(Score=round(Score,1))%>%
    mutate(Total=W01+W02+W03+W04+W05+W06+W07+W08+W09+W10+W11+W12+W13)%>%
    arrange(Tier,Division,desc(Total))%>%
    left_join({
      results%>%
        group_by(Team)%>%
        summarize(Wins=sum(Wins))
    })%>%
    arrange(Tier,Division,desc(Total),desc(Wins),desc(Score))%>%
    select(1:4,ncol(.),5:(ncol(.)-1))
  
  
  #Write the standings into something more readable  
  write.csv(standings,"standings.csv",row.names=F)
  
  tiers<-c("Tier 1","Tier 2","Tier 3","Tier 4")
  divs<-c("West","South","Midwest","East")
  
  i<-1
  for(tier in tiers){
    tmp<-standings%>%
      filter(Tier==tier)
    tmp2<-rbind(tmp[1:8,],rep("",ncol(tmp)),tmp[9:16,],
                rep("",ncol(tmp)),tmp[17:24,],
                rep("",ncol(tmp)),tmp[25:32,])
    write.xlsx(tmp2,"Standings.xlsx",sheetName=tier,append=ifelse(i==1,F,T))
    
    tmp3<-tmp%>%
      arrange(desc(Total),desc(Wins),desc(Score))%>%
      select(1,Total,3:ncol(tmp))
    write.xlsx(tmp3,"Standings.xlsx",sheetName=paste0(tier,"All"),append=T)
    i<-i+1
    
  }
  
}


#START OF WEEK 14: Points 4
{
  roster<-read.csv("roster2031week13.csv")
  teams<-read.csv("allteamsweek13.csv")
  
  load("results.all")
  
  
  resultstotal<-results%>%
    group_by(Team)%>%
    summarize(Points=sum(Points),
              Wins=sum(Wins))
  
  #Get Tier 1 Week 14 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:8){
    team.list<-teams%>%
      filter(Level=="Tier 1")%>%
      select(Team,Division,Score)%>%
      left_join(resultstotal)%>%
      arrange(Division,desc(Points),desc(Wins),desc(Score))%>%
      group_by(Division)%>%
      slice(i)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:8) assign(paste("tourney",i,sep=""),run.tourney4(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d","e","f","g","h")
  for(i in 1:8) save(list=paste("tourney",i,sep=""),file=paste("Tier1Week14",ltrs[i],sep=""))
  
  show.tourney4(tourney8)
  
  
  #Get Tier 2 Week 14 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:8){
    team.list<-teams%>%
      filter(Level=="Tier 2")%>%
      select(Team,Division,Score)%>%
      left_join(resultstotal)%>%
      arrange(Division,desc(Points),desc(Wins),desc(Score))%>%
      group_by(Division)%>%
      slice(i)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:8) assign(paste("tourney",i,sep=""),run.tourney4(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d","e","f","g","h")
  for(i in 1:8) save(list=paste("tourney",i,sep=""),file=paste("Tier2Week14",ltrs[i],sep=""))
  
  show.tourney4(tourney8)
  
  
  #Get Tier 3 Week 14 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:8){
    team.list<-teams%>%
      filter(Level=="Tier 3")%>%
      select(Team,Division,Score)%>%
      left_join(resultstotal)%>%
      arrange(Division,desc(Points),desc(Wins),desc(Score))%>%
      group_by(Division)%>%
      slice(i)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:8) assign(paste("tourney",i,sep=""),run.tourney4(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d","e","f","g","h")
  for(i in 1:8) save(list=paste("tourney",i,sep=""),file=paste("Tier3Week14",ltrs[i],sep=""))
  
  show.tourney4(tourney8)
  
  
  #Get Tier 4 Week 14 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:8){
    team.list<-teams%>%
      filter(Level=="Tier 4")%>%
      select(Team,Division,Score)%>%
      left_join(resultstotal)%>%
      arrange(Division,desc(Points),desc(Wins),desc(Score))%>%
      group_by(Division)%>%
      slice(i)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:8) assign(paste("tourney",i,sep=""),run.tourney4(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d","e","f","g","h")
  for(i in 1:8) save(list=paste("tourney",i,sep=""),file=paste("Tier4Week14",ltrs[i],sep=""))
  
  show.tourney4(tourney8)
  
  
  
  
  
  boxscore1<-update.wl.and.save(14,1)
  
  
  boxscore2<-update.wl.and.save(14,2)
  
  
  boxscore3<-update.wl.and.save(14,3)
  
  
  boxscore4<-update.wl.and.save(14,4)
  
  
  boxscore.all<-rbind(boxscore1,boxscore2,boxscore3,boxscore4)
  
  
  week.stats<-roster%>%
    left_join(boxscore.all)%>%
    mutate(Week=14)%>%
    select(1,2,21,3:7,9:20)%>%
    mutate(PerfAim=(Hits+Blocked+Caught)/Throws,
           PerfThrow=1-(Blocked+2*Caught)/(Hits+Blocked+Caught),
           PerfSpeed=Dodges/Targeted,
           PerfHands=(Blocks+2*Catches)/(HitA+Blocks+Catches),
           PerfOff=PerfAim+PerfThrow,
           PerfDef=PerfSpeed+PerfHands,
           PerfTotal=PerfOff+PerfDef)
  
  
  #for first week
  #write.csv(week.stats,"SeasonStats.csv",row.names=F)
  
  #for subsequent weeks
  season.stats<-read.csv("SeasonStats.csv")
  
  write.csv(rbind(season.stats,week.stats),"SeasonStats.csv",row.names=F)
  
  ## Here I have updated the rosters based on the week's performance
  ## the label "week1" denotes ratings AFTER week 1
  
  roster.new<-update.roster(roster,boxscore.all)
  
  write.csv(roster.new,"roster2031week14.csv",row.names=F)
  
  teams.new<-update.teams(teams,roster.new)
  
  write.csv(teams.new,"allteamsweek14.csv",row.names=F)
  
  update.results(wk=14)
  
  ##Already done for week 1
  tmp<-get.pow(boxscore.all,1,14)
  write.xlsx(tmp,"powweek14.xlsx",sheetName="Tier 1",append=F)
  tmp<-get.pow(boxscore.all,2,14)
  write.xlsx(tmp,"powweek14.xlsx",sheetName="Tier 2",append=T)
  tmp<-get.pow(boxscore.all,3,14)
  write.xlsx(tmp,"powweek14.xlsx",sheetName="Tier 3",append=T)
  tmp<-get.pow(boxscore.all,4,14)
  write.xlsx(tmp,"powweek14.xlsx",sheetName="Tier 4",append=T)
  
  
  tmp<-get.pow.running(1)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 1",append=F)
  tmp<-get.pow.running(2)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 2",append=T)
  tmp<-get.pow.running(3)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 3",append=T)
  tmp<-get.pow.running(4)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 4",append=T)
  
  load("results.all")
  
  standings<-results%>%
    mutate(Week=ifelse(Week>=10,paste0("W",Week),paste0("W0",Week)))%>%
    left_join(teams)%>%
    select(1,2,7,9,3,4)%>%
    spread(Week,Points)%>%
    mutate(Score=round(Score,1))%>%
    mutate(Total=W01+W02+W03+W04+W05+W06+W07+W08+W09+W10+W11+W12+W13+W14)%>%
    arrange(Tier,Division,desc(Total))%>%
    left_join({
      results%>%
        group_by(Team)%>%
        summarize(Wins=sum(Wins))
    })%>%
    arrange(Tier,Division,desc(Total),desc(Wins),desc(Score))%>%
    select(1:4,ncol(.),5:(ncol(.)-1))
  
  #Write the standings into something more readable  
  write.csv(standings,"standings.csv",row.names=F)
  
  tiers<-c("Tier 1","Tier 2","Tier 3","Tier 4")
  divs<-c("West","South","Midwest","East")
  
  i<-1
  for(tier in tiers){
    tmp<-standings%>%
      filter(Tier==tier)
    tmp2<-rbind(tmp[1:8,],rep("",ncol(tmp)),tmp[9:16,],
                rep("",ncol(tmp)),tmp[17:24,],
                rep("",ncol(tmp)),tmp[25:32,])
    write.xlsx(tmp2,"Standings.xlsx",sheetName=tier,append=ifelse(i==1,F,T))
    
    tmp3<-tmp%>%
      arrange(desc(Total))%>%
      select(1,Total,3:ncol(tmp))
    write.xlsx(tmp3,"Standings.xlsx",sheetName=paste0(tier,"All"),append=T)
    i<-i+1
  }
  
}


#START OF WEEK 15: Random 8
{
  roster<-read.csv("roster2031week14.csv")
  teams<-read.csv("allteamsweek14.csv")
  
  load("results.all")
  
  resultstotal<-results%>%
    group_by(Team)%>%
    summarize(Points=sum(Points),
              Wins=sum(Wins))
  
  #Get Tier 1 Week 15 team lists
  divs<-c("West","South","Midwest","East")
  team.list<-teams%>%
    filter(Level=="Tier 1")%>%
    select(Team,Score)%>%
    mutate(Rand=runif(32))%>%
    arrange(desc(Rand))%>%
    mutate(Tourney=rep(1:4,each=8))%>%
    select(-Rand)%>%
    left_join(resultstotal)%>%
    arrange(Tourney,desc(Points),desc(Wins),desc(Score))%>%
    select(Team)%>%
    pull()%>%
    as.character()
  for(i in 1:4) assign(paste0("team.list",i),team.list[(8*(i-1)+1):(8*i)])
    
  
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier1Week15",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  #Get Tier 2 Week 15 team lists
  divs<-c("West","South","Midwest","East")
  team.list<-teams%>%
    filter(Level=="Tier 2")%>%
    select(Team,Score)%>%
    mutate(Rand=runif(32))%>%
    arrange(desc(Rand))%>%
    mutate(Tourney=rep(1:4,each=8))%>%
    select(-Rand)%>%
    left_join(resultstotal)%>%
    arrange(Tourney,desc(Points),desc(Wins),desc(Score))%>%
    select(Team)%>%
    pull()%>%
    as.character()
  for(i in 1:4) assign(paste0("team.list",i),team.list[(8*(i-1)+1):(8*i)])
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier2Week15",ltrs[i],sep=""))
  
  show.tourney(tourney4)
  
  
  #Get Tier 3 Week 15 team lists
  divs<-c("West","South","Midwest","East")
  team.list<-teams%>%
    filter(Level=="Tier 3")%>%
    select(Team,Score)%>%
    mutate(Rand=runif(32))%>%
    arrange(desc(Rand))%>%
    mutate(Tourney=rep(1:4,each=8))%>%
    select(-Rand)%>%
    left_join(resultstotal)%>%
    arrange(Tourney,desc(Points),desc(Wins),desc(Score))%>%
    select(Team)%>%
    pull()%>%
    as.character()
  for(i in 1:4) assign(paste0("team.list",i),team.list[(8*(i-1)+1):(8*i)])
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier3Week15",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  #Get Tier 4 Week 15 team lists
  divs<-c("West","South","Midwest","East")
  team.list<-teams%>%
    filter(Level=="Tier 4")%>%
    select(Team,Score)%>%
    mutate(Rand=runif(32))%>%
    arrange(desc(Rand))%>%
    mutate(Tourney=rep(1:4,each=8))%>%
    select(-Rand)%>%
    left_join(resultstotal)%>%
    arrange(Tourney,desc(Points),desc(Wins),desc(Score))%>%
    select(Team)%>%
    pull()%>%
    as.character()
  for(i in 1:4) assign(paste0("team.list",i),team.list[(8*(i-1)+1):(8*i)])
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier4Week15",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  
  
  
  
  boxscore1<-update.wl.and.save(15,1)
  
  
  boxscore2<-update.wl.and.save(15,2)
  
  
  boxscore3<-update.wl.and.save(15,3)
  
  
  boxscore4<-update.wl.and.save(15,4)
  
  
  boxscore.all<-rbind(boxscore1,boxscore2,boxscore3,boxscore4)
  
  
  week.stats<-roster%>%
    left_join(boxscore.all)%>%
    mutate(Week=15)%>%
    select(1,2,21,3:7,9:20)%>%
    mutate(PerfAim=(Hits+Blocked+Caught)/Throws,
           PerfThrow=1-(Blocked+2*Caught)/(Hits+Blocked+Caught),
           PerfSpeed=Dodges/Targeted,
           PerfHands=(Blocks+2*Catches)/(HitA+Blocks+Catches),
           PerfOff=PerfAim+PerfThrow,
           PerfDef=PerfSpeed+PerfHands,
           PerfTotal=PerfOff+PerfDef)
  
  
  #for first week
  #write.csv(week.stats,"SeasonStats.csv",row.names=F)
  
  #for subsequent weeks
  season.stats<-read.csv("SeasonStats.csv")
  
  write.csv(rbind(season.stats,week.stats),"SeasonStats.csv",row.names=F)
  
  ## Here I have updated the rosters based on the week's performance
  ## the label "week1" denotes ratings AFTER week 1
  
  roster.new<-update.roster(roster,boxscore.all)
  
  write.csv(roster.new,"roster2031week15.csv",row.names=F)
  
  teams.new<-update.teams(teams,roster.new)
  
  write.csv(teams.new,"allteamsweek15.csv",row.names=F)
  
  update.results(wk=15)
  
  ##Already done for week 1
  tmp<-get.pow(boxscore.all,1,15)
  write.xlsx(tmp,"powweek15.xlsx",sheetName="Tier 1",append=F)
  tmp<-get.pow(boxscore.all,2,15)
  write.xlsx(tmp,"powweek15.xlsx",sheetName="Tier 2",append=T)
  tmp<-get.pow(boxscore.all,3,15)
  write.xlsx(tmp,"powweek15.xlsx",sheetName="Tier 3",append=T)
  tmp<-get.pow(boxscore.all,4,15)
  write.xlsx(tmp,"powweek15.xlsx",sheetName="Tier 4",append=T)
  
  
  tmp<-get.pow.running(1)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 1",append=F)
  tmp<-get.pow.running(2)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 2",append=T)
  tmp<-get.pow.running(3)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 3",append=T)
  tmp<-get.pow.running(4)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 4",append=T)
  
  load("results.all")
  
  standings<-results%>%
    mutate(Week=ifelse(Week>=10,paste0("W",Week),paste0("W0",Week)))%>%
    left_join(teams)%>%
    select(1,2,7,9,3,4)%>%
    spread(Week,Points)%>%
    mutate(Score=round(Score,1))%>%
    mutate(Total=W01+W02+W03+W04+W05+W06+W07+W08+W09+W10+W11+W12+W13+W14+W15)%>%
    arrange(Tier,Division,desc(Total))%>%
    left_join({
      results%>%
        group_by(Team)%>%
        summarize(Wins=sum(Wins))
    })%>%
    arrange(Tier,Division,desc(Total),desc(Wins),desc(Score))%>%
    select(1:4,ncol(.),5:(ncol(.)-1))
  
  
  #Write the standings into something more readable  
  write.csv(standings,"standings.csv",row.names=F)
  
  tiers<-c("Tier 1","Tier 2","Tier 3","Tier 4")
  divs<-c("West","South","Midwest","East")
  
  i<-1
  for(tier in tiers){
    tmp<-standings%>%
      filter(Tier==tier)
    tmp2<-rbind(tmp[1:8,],rep("",ncol(tmp)),tmp[9:16,],
                rep("",ncol(tmp)),tmp[17:24,],
                rep("",ncol(tmp)),tmp[25:32,])
    write.xlsx(tmp2,"Standings.xlsx",sheetName=tier,append=ifelse(i==1,F,T))
    
    tmp3<-tmp%>%
      arrange(desc(Total),desc(Wins),desc(Score))%>%
      select(1,Total,3:ncol(tmp))
    write.xlsx(tmp3,"Standings.xlsx",sheetName=paste0(tier,"All"),append=T)
    i<-i+1
    
  }
  
}


#START OF WEEK 16: Division 8
{
  roster<-read.csv("roster2031week15.csv")
  teams<-read.csv("allteamsweek15.csv")
  
  load("results.all")
  
  resultstotal<-results%>%
    group_by(Team)%>%
    summarize(Points=sum(Points),
              Wins=sum(Wins))
  
  #Get Tier 1 Week 16 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 1",Division==divs[i])%>%
      select(Team,Score)%>%
      left_join(resultstotal)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier1Week16",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  #Get Tier 2 Week 16 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 2",Division==divs[i])%>%
      select(Team,Score)%>%
      left_join(resultstotal)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier2Week16",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  #Get Tier 3 Week 16 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 3",Division==divs[i])%>%
      select(Team,Score)%>%
      left_join(resultstotal)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier3Week16",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  #Get Tier 4 Week 16 team lists
  divs<-c("West","South","Midwest","East")
  for(i in 1:4){
    team.list<-teams%>%
      filter(Level=="Tier 4",Division==divs[i])%>%
      select(Team,Score)%>%
      left_join(resultstotal)%>%
      arrange(desc(Points),desc(Wins),desc(Score))%>%
      select(Team)%>%
      pull()%>%
      as.character()
    assign(paste0("team.list",i),team.list)
  }
  
  for(i in 1:4) assign(paste("tourney",i,sep=""),run.tourney8(get(paste("team.list",i,sep=""))))
  
  ltrs<-c("a","b","c","d")
  for(i in 1:4) save(list=paste("tourney",i,sep=""),file=paste("Tier4Week16",ltrs[i],sep=""))
  
  show.tourney(tourney1)
  
  
  
  
  
  
  boxscore1<-update.wl.and.save(16,1)
  
  
  boxscore2<-update.wl.and.save(16,2)
  
  
  boxscore3<-update.wl.and.save(16,3)
  
  
  boxscore4<-update.wl.and.save(16,4)
  
  
  boxscore.all<-rbind(boxscore1,boxscore2,boxscore3,boxscore4)
  
  
  week.stats<-roster%>%
    left_join(boxscore.all)%>%
    mutate(Week=16)%>%
    select(1,2,21,3:7,9:20)%>%
    mutate(PerfAim=(Hits+Blocked+Caught)/Throws,
           PerfThrow=1-(Blocked+2*Caught)/(Hits+Blocked+Caught),
           PerfSpeed=Dodges/Targeted,
           PerfHands=(Blocks+2*Catches)/(HitA+Blocks+Catches),
           PerfOff=PerfAim+PerfThrow,
           PerfDef=PerfSpeed+PerfHands,
           PerfTotal=PerfOff+PerfDef)
  
  
  #for first week
  #write.csv(week.stats,"SeasonStats.csv",row.names=F)
  
  #for subsequent weeks
  season.stats<-read.csv("SeasonStats.csv")
  
  write.csv(rbind(season.stats,week.stats),"SeasonStats.csv",row.names=F)
  
  ## Here I have updated the rosters based on the week's performance
  ## the label "week1" denotes ratings AFTER week 1
  
  roster.new<-update.roster(roster,boxscore.all)
  
  write.csv(roster.new,"roster2031week16.csv",row.names=F)
  
  teams.new<-update.teams(teams,roster.new)
  
  write.csv(teams.new,"allteamsweek16.csv",row.names=F)
  
  update.results(wk=16)
  
  ##Already done for week 1
  tmp<-get.pow(boxscore.all,1,16)
  write.xlsx(tmp,"powweek16.xlsx",sheetName="Tier 1",append=F)
  tmp<-get.pow(boxscore.all,2,16)
  write.xlsx(tmp,"powweek16.xlsx",sheetName="Tier 2",append=T)
  tmp<-get.pow(boxscore.all,3,16)
  write.xlsx(tmp,"powweek16.xlsx",sheetName="Tier 3",append=T)
  tmp<-get.pow(boxscore.all,4,16)
  write.xlsx(tmp,"powweek16.xlsx",sheetName="Tier 4",append=T)
  
  
  tmp<-get.pow.running(1)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 1",append=F)
  tmp<-get.pow.running(2)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 2",append=T)
  tmp<-get.pow.running(3)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 3",append=T)
  tmp<-get.pow.running(4)
  write.xlsx(tmp,"powrunning.xlsx",sheetName="Tier 4",append=T)
  
  load("results.all")
  
  standings<-results%>%
    mutate(Week=ifelse(Week>=10,paste0("W",Week),paste0("W0",Week)))%>%
    left_join(teams)%>%
    select(1,2,7,9,3,4)%>%
    spread(Week,Points)%>%
    mutate(Score=round(Score,1))%>%
    mutate(Total=W01+W02+W03+W04+W05+W06+W07+W08+W09+W10+W11+W12+W13+W14+W15+W16)%>%
    arrange(Tier,Division,desc(Total))%>%
    left_join({
      results%>%
        group_by(Team)%>%
        summarize(Wins=sum(Wins))
    })%>%
    arrange(Tier,Division,desc(Total),desc(Wins),desc(Score))%>%
    select(1:4,ncol(.),5:(ncol(.)-1))
  
  
  #Write the standings into something more readable  
  write.csv(standings,"standings.csv",row.names=F)
  
  tiers<-c("Tier 1","Tier 2","Tier 3","Tier 4")
  divs<-c("West","South","Midwest","East")
  
  i<-1
  for(tier in tiers){
    tmp<-standings%>%
      filter(Tier==tier)
    tmp2<-rbind(tmp[1:8,],rep("",ncol(tmp)),tmp[9:16,],
                rep("",ncol(tmp)),tmp[17:24,],
                rep("",ncol(tmp)),tmp[25:32,])
    write.xlsx(tmp2,"Standings.xlsx",sheetName=tier,append=ifelse(i==1,F,T))
    
    tmp3<-tmp%>%
      arrange(desc(Total),desc(Wins),desc(Score))%>%
      select(1,Total,3:ncol(tmp))
    write.xlsx(tmp3,"Standings.xlsx",sheetName=paste0(tier,"All"),append=T)
    i<-i+1
    
  }
  
}



#START OF PLAYOFFS
roster<-read.csv("roster2031week16.csv")
teams<-read.csv("allteamsweek16.csv")

load("results.all")

resultstotal<-results%>%
  group_by(Team)%>%
  summarize(Points=sum(Points),
            Wins=sum(Wins))

#Get Tier 4 Playoff team lists
team.list<-teams%>%
  filter(Level=="Tier 4")%>%
  select(Team,Score)%>%
  left_join(resultstotal)%>%
  arrange(desc(Points),desc(Wins),desc(Score))%>%
  slice(5:12)%>%
  select(Team)%>%
  pull()%>%
  as.character()

assign("tourneyp1",run.tourney.playoff(team.list))

save(tourneyp1,file="Tier4Playoff1")

show.tourney.playoff(tourneyp1)

team.list2<-teams%>%
  filter(Level=="Tier 4")%>%
  select(Team,Score)%>%
  left_join(resultstotal)%>%
  arrange(desc(Points),desc(Wins),desc(Score))%>%
  slice(1:4)%>%
  select(Team)%>%
  pull()%>%
  as.character()
team.list2<-c(team.list2,tourneyp1$finishorder[1:4])

assign("tourneyp2",run.tourney.playoff(team.list2))

save(tourneyp2,file="Tier4Playoff2")

show.tourney.playoff(tourneyp2)


team.list3<-tourneyp2$finishorder[1:4]
assign("tourneyp3",run.tourney4(team.list3))
save(tourneyp3,file="Tier4Playoff3")

show.tourney4(tourneyp3)




#Get Tier 3 Playoff team lists
team.list<-teams%>%
  filter(Level=="Tier 3")%>%
  select(Team,Score)%>%
  left_join(resultstotal)%>%
  arrange(desc(Points),desc(Wins),desc(Score))%>%
  slice(5:12)%>%
  select(Team)%>%
  pull()%>%
  as.character()

assign("tourneyp1",run.tourney.playoff(team.list))

save(tourneyp1,file="Tier3Playoff1")

show.tourney.playoff(tourneyp1)

team.list2<-teams%>%
  filter(Level=="Tier 3")%>%
  select(Team,Score)%>%
  left_join(resultstotal)%>%
  arrange(desc(Points),desc(Wins),desc(Score))%>%
  slice(1:4)%>%
  select(Team)%>%
  pull()%>%
  as.character()
team.list2<-c(team.list2,tourneyp1$finishorder[1:4])

assign("tourneyp2",run.tourney.playoff(team.list2))

save(tourneyp2,file="Tier3Playoff2")

show.tourney.playoff(tourneyp2)



team.list3<-tourneyp2$finishorder[1:4]
assign("tourneyp3",run.tourney4(team.list3))
save(tourneyp3,file="Tier3Playoff3")

show.tourney4(tourneyp3)







#Get Tier 2 Playoff team lists
team.list<-teams%>%
  filter(Level=="Tier 2")%>%
  select(Team,Score)%>%
  left_join(resultstotal)%>%
  arrange(desc(Points),desc(Wins),desc(Score))%>%
  slice(5:12)%>%
  select(Team)%>%
  pull()%>%
  as.character()

assign("tourneyp1",run.tourney.playoff(team.list))

save(tourneyp1,file="Tier2Playoff1")

show.tourney.playoff(tourneyp1)

team.list2<-teams%>%
  filter(Level=="Tier 2")%>%
  select(Team,Score)%>%
  left_join(resultstotal)%>%
  arrange(desc(Points),desc(Wins),desc(Score))%>%
  slice(1:4)%>%
  select(Team)%>%
  pull()%>%
  as.character()
team.list2<-c(team.list2,tourneyp1$finishorder[1:4])

assign("tourneyp2",run.tourney.playoff(team.list2))

save(tourneyp2,file="Tier2Playoff2")

show.tourney.playoff(tourneyp2)



team.list3<-tourneyp2$finishorder[1:4]
assign("tourneyp3",run.tourney4(team.list3))
save(tourneyp3,file="Tier2Playoff3")

show.tourney4(tourneyp3)




#Get Tier 1 Playoff team lists
team.list<-teams%>%
  filter(Level=="Tier 1")%>%
  select(Team,Score)%>%
  left_join(resultstotal)%>%
  arrange(desc(Points),desc(Wins),desc(Score))%>%
  slice(5:12)%>%
  select(Team)%>%
  pull()%>%
  as.character()

assign("tourneyp1",run.tourney.playoff(team.list))

save(tourneyp1,file="Tier1Playoff1")

show.tourney.playoff(tourneyp1)

team.list2<-teams%>%
  filter(Level=="Tier 1")%>%
  select(Team,Score)%>%
  left_join(resultstotal)%>%
  arrange(desc(Points),desc(Wins),desc(Score))%>%
  slice(1:4)%>%
  select(Team)%>%
  pull()%>%
  as.character()
team.list2<-c(team.list2,tourneyp1$finishorder[1:4])

assign("tourneyp2",run.tourney.playoff(team.list2))

save(tourneyp2,file="Tier1Playoff2")

show.tourney.playoff(tourneyp2)



team.list3<-tourneyp2$finishorder[1:4]
assign("tourneyp3",run.tourney4(team.list3))
save(tourneyp3,file="Tier1Playoff3")

show.tourney4(tourneyp3)




