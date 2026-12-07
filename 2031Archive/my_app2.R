library(shiny)

setwd("D://Barksdale Backup/tb15/")
standings<-read.csv("standings.csv")

ui<-fluidPage(
  
  titlePanel("Summary"),
  
  sidebarLayout(
    sidebarPanel(
      helpText("Sidebar"),
      
      selectInput("Tier",
                  label="Select Tier",
                  choices=list("Tier 1","Tier 2","Tier 3","Tier 4"),
                  selected="Tier 1"),
      conditionalPanel('input.Tier==="Tier 1"',
                  selectInput("team","Select Team:",
                  choices=standings%>%filter(Tier=="Tier 1")%>%select(Team)%>%pull()%>%as.character(),
                  selected=NULL)),
      conditionalPanel('input.Tier==="Tier 2"',
                  selectInput("team","Select Team:",
                  choices=standings%>%filter(Tier=="Tier 2")%>%select(Team)%>%pull()%>%as.character(),
                  selected=NULL)),
      conditionalPanel('input.Tier==="Tier 3"',
                  selectInput("team","Select Team:",
                  choices=standings%>%filter(Tier=="Tier 3")%>%select(Team)%>%pull()%>%as.character(),
                  selected=NULL)),
      conditionalPanel('input.Tier==="Tier 4"',
                  selectInput("team","Select Team:",
                  choices=standings%>%filter(Tier=="Tier 4")%>%select(Team)%>%pull()%>%as.character(),
                  selected=NULL))
      
      
                       
    ),
    mainPanel(
      tabsetPanel(
        id='tab',
        tabPanel("ByConf",tableOutput("standings")),
        tabPanel("Overall",tableOutput("results")),
        tabPanel("WL by Team",tableOutput("wlteam"))
      )
    )
    
  )
) 



server<-function(input,output){
  
  
  output$standings<-renderTable({
    standings%>%
      filter(Tier==input$Tier)%>%
      select(1,3,4,ncol(standings),5:(ncol(standings)-1))
  })
  output$results<-renderTable({
    standings%>%
      filter(Tier==input$Tier)%>%
      arrange(desc(Total))%>%
      select(1,3,4,ncol(standings),5:(ncol(standings)-1))
  })
  output$wlteam<-renderTable({
    load(paste0("Tier",substr(input$Tier,6,6),"WLMatrix8"))
    load(paste0("Tier",substr(input$Tier,6,6),"WLGamesMatrix8"))
    print(row.names(wlmatrix))
    print(input$team)
    tmp<-cbind(wlmatrix[row.names(wlmatrix)==input$team,],
               wlmatrix[,colnames(wlmatrix)==input$team],
               wlgamesmatrix[row.names(wlgamesmatrix)==input$team,],
               wlgamesmatrix[,colnames(wlgamesmatrix)==input$team])
    tmp<-tmp[-(row.names(tmp)==input$team),]
    rbind(colSums(tmp),tmp)
    
  },
  rownames=T,
  digits=0)
}



shinyApp(ui=ui,server=server)
