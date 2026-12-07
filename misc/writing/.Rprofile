# Quarto renders the results document from misc/writing/, where R does not read the project's .Rprofile: use the
# project's renv library here too (skipped in Docker, where RENV_ACTIVATE_PROJECT=FALSE).
local({
  project <- normalizePath("../..")
  if (file.exists(file.path(project, "renv", "activate.R"))) {
    Sys.setenv(RENV_PROJECT = project)
    source(file.path(project, "renv", "activate.R"))
  }
})
