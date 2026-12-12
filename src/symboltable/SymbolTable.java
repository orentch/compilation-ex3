/***********/
/* PACKAGE */
/***********/
package symboltable;

/*******************/
/* GENERAL IMPORTS */
/*******************/
import java.io.PrintWriter;

/*******************/
/* PROJECT IMPORTS */
/*******************/
import types.*;

/****************/
/* SYMBOL TABLE */
/****************/
public class SymbolTable
{
	private int hashArraySize = 13;
	
	/**********************************************/
	/* The actual symbol table data structure ... */
	/**********************************************/
	private SymbolTableEntry[] table = new SymbolTableEntry[hashArraySize];
	private SymbolTableEntry top;
	private int topIndex = 0;
	private int scopeDepth = 0;

	/********************************************************/
	/* Active semantic context (updated by class/func ASTs) */
	/********************************************************/
	public TypeClass currentClass = null;
	public Type currentReturnType = null;
	
	/**************************************************************/
	/* A very primitive hash function for exposition purposes ... */
	/**************************************************************/
	private int hash(String s)
	{
		if (s.charAt(0) == 'l') {return 1;}
		if (s.charAt(0) == 'm') {return 1;}
		if (s.charAt(0) == 'r') {return 3;}
		if (s.charAt(0) == 'i') {return 6;}
		if (s.charAt(0) == 'd') {return 6;}
		if (s.charAt(0) == 'k') {return 6;}
		if (s.charAt(0) == 'f') {return 6;}
		if (s.charAt(0) == 'S') {return 6;}
		return 12;
	}

	/****************************************************************************/
	/* Enter a variable, function, class type or array type to the symbol table */
	/****************************************************************************/
	private void enterInternal(String name, Type t, boolean isType)
	{
		/*************************************************/
		/* [1] Compute the hash value for this new entry */
		/*************************************************/
		int hashValue = hash(name);

		/******************************************************************************/
		/* [2] Extract what will eventually be the next entry in the hashed position  */
		/*     NOTE: this entry can very well be null, but the behaviour is identical */
		/******************************************************************************/
		SymbolTableEntry next = table[hashValue];
	
		/**************************************************************************/
		/* [3] Prepare a new symbol table entry with name, type, next and prevtop */
		/**************************************************************************/
		SymbolTableEntry e = new SymbolTableEntry(name,t,hashValue,next,top, topIndex++);
		e.isType = isType;

		/**********************************************/
		/* [4] Update the top of the symbol table ... */
		/**********************************************/
		top = e;
		
		/****************************************/
		/* [5] Enter the new entry to the table */
		/****************************************/
		table[hashValue] = e;
		
		/**************************/
		/* [6] Print Symbol Table */
		/**************************/
		printMe();
	}
	
	public void enter(String name, Type t)
	{
		enterInternal(name, t, false);
	}

	/*****************************************************/
	/* Enter a type name (primitive, class, array)       */
	/*****************************************************/
	public void enterType(String name, Type t)
	{
		enterInternal(name, t, true);
	}

	private SymbolTableEntry findEntry(String name)
	{
		if (name == null || name.isEmpty())
		{
			return null;
		}
		for (SymbolTableEntry e = table[hash(name)]; e != null; e = e.next)
		{
			if (name.equals(e.name))
			{
				return e;
			}
		}
		return null;
	}

	/***********************************************/
	/* Find the inner-most scope element with name */
	/***********************************************/
	public Type find(String name)
	{
		SymbolTableEntry e = findEntry(name);
		return (e != null) ? e.type : null;
	}

	/*********************************************************/
	/* Find name only if its innermost binding is a type     */
	/*********************************************************/
	public Type findType(String name)
	{
		SymbolTableEntry e = findEntry(name);
		return (e != null && e.isType) ? e.type : null;
	}

	/*********************************************************/
	/* Find name only if its innermost binding is a non-type */
	/*********************************************************/
	public Type findValue(String name)
	{
		SymbolTableEntry e = findEntry(name);
		return (e != null && !e.isType) ? e.type : null;
	}

	/***************************************************************/
	/* Find name only within the current (innermost) scope         */
	/***************************************************************/
	public Type findInCurrentScope(String name)
	{
		if (name == null)
		{
			return null;
		}
		for (SymbolTableEntry e = top; e != null; e = e.prevtop)
		{
			if ("SCOPE-BOUNDARY".equals(e.name))
			{
				return null;
			}
			if (name.equals(e.name))
			{
				return e.type;
			}
		}
		return null;
	}

	public boolean inGlobalScope()
	{
		return scopeDepth == 0;
	}

	/***************************************************************************/
	/* begine scope = Enter the <SCOPE-BOUNDARY> element to the data structure */
	/***************************************************************************/
	public void beginScope()
	{
		scopeDepth++;

		/************************************************************************/
		/* Though <SCOPE-BOUNDARY> entries are present inside the symbol table, */
		/* they are not really types. In order to be able to debug print them,  */
		/* a special TYPE_FOR_SCOPE_BOUNDARIES was developed for them. This     */
		/* class only contain their type name which is the bottom sign: _|_     */
		/************************************************************************/
		enter(
			"SCOPE-BOUNDARY",
			new TypeForScopeBoundaries("NONE"));

		/*********************************************/
		/* Print the symbol table after every change */
		/*********************************************/
		printMe();
	}

	/********************************************************************************/
	/* end scope = Keep popping elements out of the data structure,                 */
	/* from most recent element entered, until a <NEW-SCOPE> element is encountered */
	/********************************************************************************/
	public void endScope()
	{
		/**************************************************************************/
		/* Pop elements from the symbol table stack until a SCOPE-BOUNDARY is hit */		
		/**************************************************************************/
		while (top.name != "SCOPE-BOUNDARY")
		{
			table[top.index] = top.next;
			topIndex = topIndex -1;
			top = top.prevtop;
		}
		/**************************************/
		/* Pop the SCOPE-BOUNDARY sign itself */		
		/**************************************/
		if (top != null)
		{
			table[top.index] = top.next;
			topIndex = topIndex - 1;
			top = top.prevtop;
		}
		if (scopeDepth > 0)
		{
			scopeDepth--;
		}

		/*********************************************/
		/* Print the symbol table after every change */		
		/*********************************************/
		printMe();
	}
	
	public static int n=0;
	
	public void printMe()
	{
		/* Disabled for ex3: Graphviz generation is forbidden during execution */
		return;
	}
	
	/**************************************/
	/* USUAL SINGLETON IMPLEMENTATION ... */
	/**************************************/
	private static SymbolTable instance = null;

	/*****************************/
	/* PREVENT INSTANTIATION ... */
	/*****************************/
	protected SymbolTable() {}

	/******************************/
	/* GET SINGLETON INSTANCE ... */
	/******************************/
	public static SymbolTable getInstance()
	{
		if (instance == null)
		{
			/*******************************/
			/* [0] The instance itself ... */
			/*******************************/
			instance = new SymbolTable();

			/*****************************************/
			/* [1] Enter primitive types int, string */
			/*****************************************/
			instance.enterType("int",    TypeInt.getInstance());
			instance.enterType("string", TypeString.getInstance());

			/*************************************/
			/* [2] How should we handle void ??? */
			/*************************************/
			instance.enterType("void",   TypeVoid.getInstance());

			/***************************************/
			/* [3] Enter library function PrintInt */
			/***************************************/
			instance.enter(
				"PrintInt",
				new TypeFunction(
					TypeVoid.getInstance(),
					"PrintInt",
					new TypeList(TypeInt.getInstance(), null)));

			instance.enter(
				"PrintString",
				new TypeFunction(
					TypeVoid.getInstance(),
					"PrintString",
					new TypeList(TypeString.getInstance(), null)));
			
		}
		return instance;
	}

	public SymbolTableEntry findInMethodScope(String name)
	{
		if (name == null || scopeDepth < 2)
		{
			return null;
		}
		int depth = scopeDepth;
		for (SymbolTableEntry e = top; e != null; e = e.prevtop)
		{
			if ("SCOPE-BOUNDARY".equals(e.name))
			{
				depth--;
				if (depth < 2)
				{
					return null;
				}
				continue;
			}
			if (name.equals(e.name))
			{
				return e;
			}
		}
		return null;
	}
}