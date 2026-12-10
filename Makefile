CC = c++
CCFLAGS = -std=c++17 -O2 -Wall -Wextra -fPIC -MMD -MP
IFLAGS = -Iinclude

MAIN_DIR = $(shell pwd)
SRC_DIR  = src
LIB_DIR  = lib
OBJ_DIR  = obj
TEST_DIR  = tests

LIBNAME = MiniMC
SONAME  = lib$(LIBNAME).so

# Linker flags -----------------------------------------------------------------
LD = g++
LDFLAGS      = -shared -Wl,-soname,$(SONAME) -Wl,-E -Wl,-z,defs -fPIC
TEST_LDFLAGS = -L$(LIB_DIR) -l$(LIBNAME) -Wl,-rpath,$(MAIN_DIR)/$(LIB_DIR)

SRCS = $(notdir $(wildcard $(SRC_DIR)/*.cc))
OBJS = $(SRCS:.cc=.o)

# Makefile rules ---------------------------------------------------------------
.PHONY: all dirs obj lib test clean env debug

all: dirs obj lib test

# ---- directories -------------------------------------------------------------
dirs:
	@mkdir -p $(LIB_DIR)
	@mkdir -p $(OBJ_DIR)

# ---- Tests -----------------------------------------------------------------

TESTS = $(patsubst $(TEST_DIR)/%.cc,$(OBJ_DIR)/%,$(wildcard $(TEST_DIR)/*.cc))
  
test: $(TESTS)
	@for t in $^; do echo "== $$t"; ./$$t || exit 1; done

$(OBJ_DIR)/test_% : $(TEST_DIR)/test_%.cc $(LIB_DIR)/$(SONAME) | dirs
	$(CC) $(CCFLAGS) $(IFLAGS) $< -o $@ $(TEST_LDFLAGS)

-include $(wildcard $(OBJ_DIR)/*.d)

# ---- objects -----------------------------------------------------------------
obj: $(addprefix $(OBJ_DIR)/,$(OBJS))

$(OBJ_DIR)/%.o : $(SRC_DIR)/%.cc | dirs
	$(CC) $(CCFLAGS) $(IFLAGS) -c $< -o $@

# ---- shared library ----------------------------------------------------------
lib: $(LIB_DIR)/$(SONAME)

$(LIB_DIR)/$(SONAME): $(addprefix $(OBJ_DIR)/,$(OBJS)) | dirs
	$(LD) $(LDFLAGS) $^ -o $@ $(LIBS)

# ---- housekeeping ------------------------------------------------------------
clean:
	@rm -rf $(OBJ_DIR)
	@rm -rf $(LIB_DIR)

debug:
	@echo "SRCS: $(SRCS)"
	@echo "OBJS: $(OBJS)"

# ---- runtime environment -----------------------------------------------------
env:
	@echo 'export MINIMC=$(MAIN_DIR);'
	@echo 'export LD_LIBRARY_PATH=$${MINIMC}/$(LIB_DIR):$${LD_LIBRARY_PATH};'
