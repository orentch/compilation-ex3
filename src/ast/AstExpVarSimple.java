package ast;

import types.*;
import symboltable.*;

public class AstExpVarSimple extends AstExpVar
{
	/************************/
	/* simple variable name */
	/************************/
	public String name;	
	
	/******************/
	/* CONSTRUCTOR(S) */
	/******************/
	public AstExpVarSimple(String name)
	{
		/******************************/
		/* SET A UNIQUE SERIAL NUMBER */
		/******************************/
		serialNumber = AstNodeSerialNumber.getFresh();

		System.out.format("====================== var -> ID( %s )\n",name);
		this.name = name;
	}

	/**************************************************/
	/* The printing message for a simple var AST node */
	/**************************************************/
	public void printMe()
	{
		/**********************************/
		/* AST NODE TYPE = AST SIMPLE VAR */
		/**********************************/
		System.out.format("AST NODE SIMPLE VAR( %s )\n",name);

		/***************************************/
		/* PRINT Node to AST GRAPHVIZ DOT file */
		/***************************************/
		AstGraphviz.getInstance().logNode(
                serialNumber,
			String.format("SIMPLE\nVAR\n(%s)",name));
	}

	@Override
	public Type semantMe()
	{
		SymbolTable st = SymbolTable.getInstance();

		if (st.currentClass != null)
		{
			/* [1] Method parameters & local block variables */
			SymbolTableEntry local = st.findInMethodScope(name);
			if (local != null)
			{
				if (local.isType || local.type == null || local.type instanceof TypeFunction)
				{
					throwError();
				}
				return local.type;
			}

			/* [2] Own or inherited class members */
			Type member = st.currentClass.findMember(name);
			if (member != null)
			{
				if (!(member instanceof TypeClassVarDec))
				{
					throwError();
				}
				return ((TypeClassVarDec) member).t;
			}
		}

		/* [3] Global (or outer non-class) variable lookup */
		Type t = st.findValue(name);
		if (t == null || t instanceof TypeFunction)
		{
			throwError();
		}
		return t;
	}
}
