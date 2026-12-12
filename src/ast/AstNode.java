package ast;

public abstract class AstNode
{
	/*******************************************/
	/* The serial number is for debug purposes */
	/* In particular, it can help in creating  */
	/* a graphviz dot format of the AST ...    */
	/*******************************************/
	public int serialNumber;

	/***********************************************/
	/* Source line number for semantic error reporting */
	/***********************************************/
	public int line;

	/***********************************************/
	/* Helper to abort with ERROR(<line>)          */
	/***********************************************/
	protected void throwError()
	{
		throw new RuntimeException("ERROR(" + line + ")");
	}
	
	/***********************************************/
	/* The default message for an unknown AST node */
	/***********************************************/
	public void printMe()
	{
		System.out.print("AST NODE UNKNOWN\n");
	}

	public static <T extends AstNode> T atLine(T node, int line)
	{
		if (node != null) 
			node.line = line;
		return node;
	}
}